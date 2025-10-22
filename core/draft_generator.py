# core/draft_generator.py
import os
from dotenv import load_dotenv
from groq import Groq
from supabase import create_client
from datetime import datetime, timedelta, timezone
import json
import logging
from core.analytics import recorder as analytics_recorder

# Configure logging
logger = logging.getLogger(__name__)

# Newsletter generation constants
MAX_ARTICLES_DEFAULT = 5
MAX_ARTICLES_TO_SCORE = 50  # Get more articles to choose from for diversity
RECENT_ARTICLES_PERCENTAGE = 60  # Prefer 60% recent articles
RECENT_CUTOFF_DAYS = 7  # Articles from last 7 days are "recent"
ARTICLES_PER_SOURCE_CAP = 1  # Maximum articles per source for diversity

# LLM configuration
LLM_MODEL = "llama-3.3-70b-versatile"
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 2000
CONTENT_PREVIEW_LENGTH = 200  # Characters to show in article preview


class NewsletterGenerator:
    def __init__(self):
        load_dotenv()
        self.supabase = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
        self.groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    
    def generate_draft(self, user_style="professional", max_articles=MAX_ARTICLES_DEFAULT, style_profile_id=None):
        """Generate a newsletter draft from top-scored articles
        
        Args:
            user_style: Writing tone (professional, casual, technical, conversational)
            max_articles: Maximum number of articles to include
            style_profile_id: Optional style profile ID for personalized tone
            
        Returns:
            str: Generated newsletter content in markdown format
        """
        logger.info(f"Generating newsletter draft with style={user_style}, max_articles={max_articles}")
        
        # Get top-scored articles
        top_articles = self._get_top_articles(max_articles)
        if not top_articles:
            logger.warning("No articles available for newsletter generation")
            return "No articles available for newsletter generation."
        
        logger.info(f"Using {len(top_articles)} top articles for draft")
        
        # Generate newsletter using LLM
        # If a style_profile_id is provided, try to fetch the style prompt
        style_prompt = None
        if style_profile_id:
            try:
                from core.style_trainer import StyleTrainer
                trainer = StyleTrainer()
                style_prompt = trainer.fetch_style_prompt(style_profile_id)
                if style_prompt:
                    print(f"🎨 Using style profile: {style_profile_id}")
            except Exception as e:
                print(f"⚠️  Failed to fetch style profile: {e}")

        newsletter_draft = self._generate_with_llm(top_articles, user_style, style_prompt)
        
        # Store the draft in database
        draft_id = self._store_draft(newsletter_draft, top_articles)
        
        print(f"✅ Newsletter draft generated! (ID: {draft_id})")

        # Record analytics event for generated draft
        try:
            analytics_recorder.record_event('draft_generated', {
                'draft_id': draft_id,
                'user_style': user_style,
                'style_profile_id': style_profile_id,
                'article_count': len(top_articles)
            })
        except Exception:
            pass
        return newsletter_draft
    
    def _get_top_articles(self, max_articles):
        """Get top-scored articles for newsletter content with variety
        
        Uses a round-robin selection strategy to ensure diversity across sources.
        Prefers recent articles (60% of selection) while maintaining source variety.
        
        Args:
            max_articles: Maximum number of articles to return
            
        Returns:
            list: Selected articles with diverse sources
        """
        from core.scorer import TrendScorer
        scorer = TrendScorer()
        scored_articles = scorer.score_all_articles(limit=MAX_ARTICLES_TO_SCORE)
        
        if not scored_articles:
            return []
        
        # Selection strategy (improved for diversity):
        # - Prefer recent top-scored articles for a portion of slots
        # - Enforce a strict per-source cap and use round-robin selection
        # - Fall back to best remaining articles if needed
        selected = []
        per_source_cap = ARTICLES_PER_SOURCE_CAP

        # Determine recent cutoff (timezone-aware to match article dates)
        recent_cutoff = datetime.now(timezone.utc) - timedelta(days=RECENT_CUTOFF_DAYS)

        # Partition scored articles into recent and older lists (preserve score order)
        recent_articles = []
        older_articles = []
        for a in scored_articles:
            pub = a.get('published_at')
            try:
                if pub and 'Z' in pub:
                    pub_dt = datetime.fromisoformat(pub.replace('Z', '+00:00'))
                elif pub:
                    pub_dt = datetime.fromisoformat(pub)
                else:
                    pub_dt = None
            except Exception:
                pub_dt = None

            if pub_dt and pub_dt >= recent_cutoff:
                recent_articles.append(a)
            else:
                older_articles.append(a)

        # Helper: build per-source ordered buckets
        def build_buckets(article_list):
            buckets = {}
            for art in article_list:
                src = (art.get('sources') or {}).get('name', 'unknown').lower()
                buckets.setdefault(src, []).append(art)
            return buckets

        recent_buckets = build_buckets(recent_articles)
        overall_buckets = build_buckets(scored_articles)

        # How many recent slots to prefer (configurable percentage, rounded up)
        recent_slots = max(1, -(-max_articles * RECENT_ARTICLES_PERCENTAGE // 100))  # ceil

        # Round-robin pick from recent buckets first
        def round_robin_pick(buckets, slots, already_selected):
            picked = []
            # Convert to list of (source, queue)
            queues = {s: list(q) for s, q in buckets.items()}
            while len(picked) < slots and queues:
                removed = []
                for s in list(queues.keys()):
                    if len(picked) >= slots:
                        break
                    if len([x for x in already_selected if (x.get('sources') or {}).get('name','').lower()==s]) >= per_source_cap:
                        # this source already reached cap
                        removed.append(s)
                        continue
                    queue = queues.get(s)
                    if not queue:
                        removed.append(s)
                        continue
                    candidate = queue.pop(0)
                    # Avoid duplicates
                    if candidate in already_selected or candidate in picked:
                        continue
                    picked.append(candidate)
                    if len([x for x in already_selected+picked if (x.get('sources') or {}).get('name','').lower()==s]) >= per_source_cap:
                        removed.append(s)
                for r in removed:
                    queues.pop(r, None)
            return picked

        # 1) pick recent articles (diverse)
        recent_selected = round_robin_pick(recent_buckets, recent_slots, selected)
        selected.extend(recent_selected)

        # 2) fill remaining slots from overall buckets (round-robin)
        remaining = max_articles - len(selected)
        if remaining > 0:
            overall_selected = round_robin_pick(overall_buckets, remaining, selected)
            selected.extend(overall_selected)

        # 3) If still short (e.g., too few distinct sources), relax cap and take top remaining
        if len(selected) < max_articles:
            for art in scored_articles:
                if len(selected) >= max_articles:
                    break
                if art in selected:
                    continue
                selected.append(art)

        return selected[:max_articles]
    
    def _generate_with_llm(self, articles, user_style, style_prompt=None):
        """Generate newsletter content using Groq/Llama"""
        
        # Prepare articles context for LLM
        articles_context = ""
        for i, article in enumerate(articles, 1):
            content_preview = article['content'][:CONTENT_PREVIEW_LENGTH]
            articles_context += f"""
Article {i}: {article['title']}
Source: {article['sources']['name']}
URL: {article['url']}
Summary: {content_preview}...
---
"""
        
        current_date = datetime.now().strftime('%B %d, %Y')
        
        prompt = f"""
You are an expert newsletter writer. Create a engaging newsletter draft in a {user_style} tone.

CRITICAL FORMATTING REQUIREMENTS:
- In the Top Stories section, use NUMBERED LISTS (1., 2., 3.) NOT bullet points (* or -)
- Start with: "Daily Tech Briefing - {current_date}" as the main heading
- NO salutations like "Dear readers" or "Hello everyone"

CONTEXT:
Today's Date: {current_date}
Target Audience: Tech professionals, AI enthusiasts, and content creators

ARTICLES TO INCLUDE:
{articles_context}

NEWSLETTER STRUCTURE:
1. **Daily Tech Briefing - {current_date}** (main header)
2. **Top Stories Section** (3-5 items) - For each article:
   - Clear headline
   - 2-3 sentence summary in your own words
   - 1 sentence key takeaway/why it matters
   - Include the URL in this format: [Read more](URL)
3. **Trends to Watch** (3 trends) - Identify emerging patterns across these articles
4. **Closing Thought** - Forward-looking perspective

Please format this as a ready-to-send email newsletter with clear sections and professional formatting.
Use markdown links like [Read more](https://example.com) for all URLs.
Start directly with the content - no salutations like "Dear readers" or "Hello everyone".
"""
        # Inject style prompt if provided (concise, comes before context)
        if style_prompt:
            prompt = f"STYLE GUIDE:\n{style_prompt}\n\n" + prompt
        
        try:
            response = self.groq_client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a professional newsletter writer creating daily tech/AI briefings."},
                    {"role": "user", "content": prompt}
                ],
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS
            )
            
            draft_content = response.choices[0].message.content
            logger.info("Newsletter draft generated successfully via LLM")
            return draft_content
            
        except Exception as e:
            logger.error(f"LLM generation failed: {e}", exc_info=True)
            logger.info("Falling back to template-based generation")
            return self._generate_fallback_draft(articles)
    
    def _generate_fallback_draft(self, articles):
        """Generate a basic draft if LLM fails"""
        current_date = datetime.now().strftime('%B %d, %Y')
        draft = f"# Daily Tech Briefing - {current_date}\n\n"
        
        draft += "## Top Stories\n\n"
        for i, article in enumerate(articles, 1):
            draft += f"### {article['title']}\n"
            draft += f"*Source: {article['sources']['name']}*\n"
            draft += f"{article['content'][:150]}...\n"
            draft += f"[Read more]({article['url']})\n\n"
        
        draft += "## Trends to Watch\n"
        draft += "- AI industry partnerships and collaborations\n"
        draft += "- Enterprise AI adoption strategies\n"
        draft += "- Regional AI policy developments\n\n"
        
        draft += "## Closing Thought\n"
        draft += "The pace of AI innovation continues to accelerate, bringing both opportunities and challenges for businesses and society.\n\n"
        
        draft += "---\n*This is an automated newsletter draft.*"
        
        return draft
    
    def _store_draft(self, draft_content, articles_used):
        """Store the generated draft in database"""
        try:
            draft_data = {
                'content': draft_content,
                'articles_used': [article['id'] for article in articles_used],
                'generated_at': datetime.now().isoformat(),
                'status': 'draft'
            }
            
            response = self.supabase.table('drafts').insert(draft_data).execute()
            return response.data[0]['id'] if response.data else None
            
        except Exception as e:
            print(f"⚠️  Failed to store draft: {e}")
            return None

# Utility function
def generate_newsletter():
    generator = NewsletterGenerator()
    return generator.generate_draft()

if __name__ == "__main__":
    draft = generate_newsletter()
    print("\n" + "="*50)
    print("NEWSLETTER DRAFT:")
    print("="*50)
    print(draft)