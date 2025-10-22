"""Analytics system for CreatorPulse that combines event tracking and performance metrics.

Provides:
1. Event recording (draft_generated, draft_reviewed, email_sent)
2. KPI computation (review times, acceptance rates, etc.)
3. Newsletter performance stats
4. Content analytics
"""
import os
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

try:
    from supabase import create_client
except Exception:
    create_client = None

load_dotenv()


class AnalyticsRecorder:
    def __init__(self):
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_KEY')
        
        if create_client and self.supabase_url and self.supabase_key:
            try:
                self.supabase = create_client(self.supabase_url, self.supabase_key)
            except Exception:
                self.supabase = None
        else:
            self.supabase = None

        # Ensure data directory exists for fallback
        self.local_path = os.path.join(os.getcwd(), 'data')
        os.makedirs(self.local_path, exist_ok=True)
        self.local_file = os.path.join(self.local_path, 'analytics_events.jsonl')

    def record_event(self, event_type, payload):
        record = {
            'event_type': event_type,
            'payload': payload,
            'timestamp': datetime.utcnow().isoformat()
        }

        # Try Supabase
        if self.supabase:
            try:
                self.supabase.table('analytics_events').insert(record).execute()
                return True
            except Exception:
                pass

        # Fallback: append to local file
        try:
            with open(self.local_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(record, default=str) + "\n")
            return True
        except Exception:
            return False

    def fetch_local_events(self):
        """Read events from local JSONL fallback (used when Supabase not configured)."""
        events = []
        if os.path.exists(self.local_file):
            try:
                with open(self.local_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            events.append(json.loads(line))
                        except Exception:
                            continue
            except Exception:
                pass
        return events

    def get_kpis(self, days_back=30):
        """Get comprehensive KPIs combining event data and performance metrics."""
        events = self.fetch_local_events()  # Start with local events
        
        # Add Supabase events if available
        if self.supabase:
            try:
                resp = self.supabase.table('analytics_events').select('*').execute()
                if resp.data:
                    events.extend(resp.data)
            except Exception:
                pass

        # Calculate event-based KPIs
        review_times = []
        reviews = 0
        accepted = 0
        sends = 0
        drafts_generated = 0

        cutoff = datetime.utcnow() - timedelta(days=days_back)
        
        for ev in events:
            # Only consider events within time window
            timestamp = datetime.fromisoformat(ev.get('timestamp').replace('Z', '+00:00'))
            if timestamp < cutoff:
                continue
                
            etype = ev.get('event_type')
            payload = ev.get('payload', {})
            
            if etype == 'draft_reviewed':
                reviews += 1
                if payload.get('accepted'):
                    accepted += 1
                rt = payload.get('review_time_seconds')
                if isinstance(rt, (int, float)):
                    review_times.append(rt)
            elif etype == 'email_sent':
                sends += 1
            elif etype == 'draft_generated':
                drafts_generated += 1

        # Calculate newsletter stats if Supabase is available
        newsletter_stats = {}
        content_stats = {}
        if self.supabase:
            try:
                # Get sending stats
                cutoff_date = (datetime.utcnow() - timedelta(days=days_back)).isoformat()
                sends_response = self.supabase.table('newsletter_logs') \
                    .select('*') \
                    .gte('sent_at', cutoff_date) \
                    .execute()
                
                newsletters = len(sends_response.data or [])
                total_sent = sum(s.get('sent_count', 0) for s in (sends_response.data or []))
                
                # Get subscriber stats
                subs_response = self.supabase.table('subscribers') \
                    .select('id, subscribed_at') \
                    .eq('is_active', True) \
                    .execute()
                
                total_subs = len(subs_response.data or [])
                
                new_subs_response = self.supabase.table('subscribers') \
                    .select('id') \
                    .eq('is_active', True) \
                    .gte('subscribed_at', cutoff_date) \
                    .execute()
                
                new_subs = len(new_subs_response.data or [])
                
                newsletter_stats = {
                    'total_newsletters': newsletters,
                    'total_emails_sent': total_sent,
                    'total_subscribers': total_subs,
                    'new_subscribers': new_subs,
                    'subscriber_growth': new_subs / max(total_subs, 1) if total_subs else 0
                }
                
                # Get content performance
                drafts_response = self.supabase.table('drafts') \
                    .select('articles_used') \
                    .gte('generated_at', cutoff_date) \
                    .execute()
                
                article_usage = {}
                for draft in drafts_response.data or []:
                    articles = draft.get('articles_used', [])
                    for article_id in articles:
                        article_usage[article_id] = article_usage.get(article_id, 0) + 1
                
                top_articles = []
                for article_id, usage_count in sorted(article_usage.items(), 
                                                    key=lambda x: x[1], 
                                                    reverse=True)[:5]:
                    article_response = self.supabase.table('raw_articles') \
                        .select('*, sources(name)') \
                        .eq('id', article_id) \
                        .execute()
                    
                    if article_response.data:
                        article = article_response.data[0]
                        top_articles.append({
                            'title': article['title'],
                            'source': article['sources']['name'],
                            'usage_count': usage_count,
                            'url': article['url']
                        })
                
                total_article_usage = sum(article_usage.values()) if article_usage else 0
                # Attach percent for each top article
                for t in top_articles:
                    t['usage_pct'] = (t['usage_count'] / total_article_usage * 100) if total_article_usage else 0

                content_stats = {
                    'top_articles': top_articles,
                    'articles_analyzed': len(article_usage),
                    'total_article_usage': total_article_usage
                }
                
            except Exception:
                pass
        else:
            # Build content stats from local events/drafts if Supabase not configured
            try:
                # Count article inclusions from local events file (if any)
                article_usage = {}
                # Look for 'draft_generated' events that include 'articles_used'
                for ev in events:
                    if ev.get('event_type') == 'draft_generated':
                        arts = ev.get('payload', {}).get('articles_used', [])
                        for aid in arts:
                            article_usage[aid] = article_usage.get(aid, 0) + 1

                top_articles = []
                total_article_usage = sum(article_usage.values()) if article_usage else 0
                for article_id, usage_count in sorted(article_usage.items(), key=lambda x: x[1], reverse=True)[:5]:
                    # We don't have titles locally, so present id and count
                    top_articles.append({
                        'title': f"Article {article_id}",
                        'source': 'local',
                        'usage_count': usage_count,
                        'url': None,
                        'usage_pct': (usage_count / total_article_usage * 100) if total_article_usage else 0
                    })

                content_stats = {
                    'top_articles': top_articles,
                    'articles_analyzed': len(article_usage),
                    'total_article_usage': total_article_usage
                }
            except Exception:
                content_stats = {}

        return {
            # Event-based metrics
            'avg_review_time_seconds': sum(review_times) / len(review_times) if review_times else None,
            'draft_acceptance_rate_pct': (accepted / reviews) * 100 if reviews else None,
            'email_send_events': sends,
            'total_review_events': reviews,
            'drafts_generated': drafts_generated,
            
            # Newsletter performance
            'total_newsletters': newsletter_stats.get('total_newsletters', 0),
            'total_emails_sent': newsletter_stats.get('total_emails_sent', 0),
            'total_subscribers': newsletter_stats.get('total_subscribers', 0),
            'new_subscribers': newsletter_stats.get('new_subscribers', 0),
            'subscriber_growth': newsletter_stats.get('subscriber_growth', 0),
            
            # Content insights
            'top_articles': content_stats.get('top_articles', []),
            'articles_analyzed': content_stats.get('articles_analyzed', 0)
        }


recorder = AnalyticsRecorder()


if __name__ == '__main__':
    # Quick test
    test_recorder = AnalyticsRecorder()
    test_recorder.record_event('test_event', {'message': 'hello'})
    print('KPIs:', test_recorder.get_kpis())