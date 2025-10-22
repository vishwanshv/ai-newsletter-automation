"""core/style_trainer.py

Provides simple writing style trainer utilities:
- Accepts a list of 20+ past newsletter texts (or file-extracted strings)
- Validates count/length
- Creates embeddings via Groq embedding API (if available) or produces simple feature vector fallback
- Stores a lightweight style profile record in Supabase (style_profiles + style_documents tables assumed)
- Returns a style_prompt string that can be injected into LLM prompts

This implementation is intentionally minimal and synchronous to keep the MVP simple.
"""
import os
from datetime import datetime
from dotenv import load_dotenv
try:
    from supabase import create_client
except Exception:
    create_client = None
import json

try:
    from groq import Groq
except Exception:
    Groq = None

MIN_DOCUMENTS = 20


class StyleTrainer:
    def __init__(self):
        load_dotenv()
        # Create supabase client only if library is present and env vars provided
        try:
            if create_client and os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_KEY'):
                self.supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
            else:
                self.supabase = None
        except Exception:
            self.supabase = None

        self.groq_client = Groq(api_key=os.getenv('GROQ_API_KEY')) if Groq and os.getenv('GROQ_API_KEY') else None

    def validate_documents(self, documents):
        """Ensure we have enough documents and they are non-empty strings."""
        if not isinstance(documents, list):
            raise ValueError('documents must be a list of text strings')

        cleaned = [d.strip() for d in documents if isinstance(d, str) and d.strip()]
        if len(cleaned) < MIN_DOCUMENTS:
            raise ValueError(f'At least {MIN_DOCUMENTS} documents required, got {len(cleaned)}')

        return cleaned

    def create_style_profile(self, user_id, documents, profile_name=None):
        """Process documents, compute embeddings (if available), store profile and return profile id and prompt string."""
        docs = self.validate_documents(documents)

        # Build a lightweight style summary (simple statistical cues)
        avg_len = sum(len(d) for d in docs) / len(docs)
        sample_titles = [d.split('\n', 1)[0][:80] for d in docs[:5]]
        tone_hints = self._extract_tone_hints(docs)

        style_prompt = self._build_style_prompt(avg_len, sample_titles, tone_hints)

        # Compute embeddings (best-effort)
        embeddings = []
        if self.groq_client:
            try:
                for d in docs:
                    emb = self.groq_client.embeddings.create(model='embed-1', input=d[:2000])
                    embeddings.append(emb.data[0].embedding if hasattr(emb, 'data') else emb)
            except Exception as e:
                # Fall back to non-embedding path
                embeddings = []
        else:
            embeddings = []

        # Store profile metadata in Supabase
        profile = {
            'user_id': user_id,
            'name': profile_name or f'style_{user_id}_{int(datetime.now().timestamp())}',
            'document_count': len(docs),
            'avg_document_length': int(avg_len),
            'tone_hints': json.dumps(tone_hints),
            'style_prompt': style_prompt,
            'created_at': datetime.now().isoformat()
        }

        try:
            resp = self.supabase.table('style_profiles').insert(profile).execute()
            profile_id = resp.data[0]['id'] if resp.data else None
        except Exception:
            profile_id = None

        # Store documents as separate records referencing the profile
        docs_payload = []
        for i, d in enumerate(docs):
            docs_payload.append({
                'profile_id': profile_id,
                'sequence': i + 1,
                'text_snippet': d[:2000],
                'created_at': datetime.now().isoformat()
            })

        try:
            if docs_payload:
                self.supabase.table('style_documents').insert(docs_payload).execute()
        except Exception:
            pass

        # Optionally store embeddings in a separate table if available
        if embeddings and profile_id:
            try:
                emb_payload = []
                for i, emb in enumerate(embeddings):
                    emb_payload.append({'profile_id': profile_id, 'sequence': i + 1, 'embedding': json.dumps(emb)})
                self.supabase.table('style_embeddings').insert(emb_payload).execute()
            except Exception:
                pass

        return profile_id, style_prompt

    def fetch_style_prompt(self, profile_id):
        """Return the stored style_prompt for a profile from DB."""
        try:
            resp = self.supabase.table('style_profiles').select('*').eq('id', profile_id).execute()
            data = resp.data
            if data:
                return data[0].get('style_prompt')
        except Exception:
            pass
        return None

    def _extract_tone_hints(self, docs):
        """A tiny heuristic to guess tone and common phrases."""
        # Look at first sentence patterns and punctuation usage
        hints = {
            'short_sentences_ratio': 0.0,
            'uses_first_person': False,
            'uses_colloquial': False,
            'common_phrases': []
        }

        short_count = 0
        phrase_counts = {}
        for d in docs:
            sentences = [s.strip() for s in d.split('.') if s.strip()]
            short_count += sum(1 for s in sentences if len(s.split()) < 8)
            lower = d.lower()
            if 'i ' in lower or "we " in lower:
                hints['uses_first_person'] = True
            if "you" in lower or "we'll" in lower or "i'm" in lower:
                hints['uses_colloquial'] = True
            for phrase in ["here's", 'quick take', 'in short', 'what this means']:
                if phrase in lower:
                    phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1

        hints['short_sentences_ratio'] = short_count / max(1, len(docs))
        hints['common_phrases'] = sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        return hints

    def _build_style_prompt(self, avg_len, sample_titles, tone_hints):
        """Construct a concise style prompt summarizing tone and structure."""
        prompt = [
            f"Voice summary: Average article length ~{avg_len} chars; prefer { 'short' if tone_hints['short_sentences_ratio']>0.5 else 'longer' } sentences.",
            f"Uses first-person: {'yes' if tone_hints['uses_first_person'] else 'no'}. Colloquial: {'yes' if tone_hints['uses_colloquial'] else 'no'}.",
            f"Sample headlines: {', '.join(sample_titles)}.",
        ]

        if tone_hints.get('common_phrases'):
            phrases = ', '.join([p for p, _ in tone_hints['common_phrases']])
            prompt.append(f"Common phrases to prefer: {phrases}.")

        # Final instruction block for LLM
        prompt.append("Instruction: Match the concise, conversational tone above. Keep summaries to 2-3 sentences and include a 1-line takeaway per article. Avoid long formal introductions.")
        return '\n'.join(prompt)


if __name__ == '__main__':
    # Quick local test harness
    trainer = StyleTrainer()
    sample_docs = [f"Sample newsletter content #{i} - quick take on topic {i}." for i in range(25)]
    try:
        pid, sp = trainer.create_style_profile('local_user', sample_docs, 'local_test')
        print('Profile ID:', pid)
        print('Style prompt preview:\n', sp)
    except Exception as e:
        print('Error:', e)
