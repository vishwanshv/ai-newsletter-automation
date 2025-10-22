# core/scorer.py
from datetime import datetime, timedelta
from supabase import create_client
import os
from dotenv import load_dotenv
import re
from collections import Counter
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Scoring constants
SCORE_RECENCY_MAX = 40
SCORE_AUTHORITY_MAX = 30
SCORE_CONTENT_MAX = 30

# Recency scoring thresholds (days)
RECENCY_THRESHOLD_EXCELLENT = 7
RECENCY_THRESHOLD_GOOD = 30
RECENCY_THRESHOLD_FAIR = 90
RECENCY_THRESHOLD_POOR = 365

# Recency score values
RECENCY_SCORE_EXCELLENT = 40
RECENCY_SCORE_GOOD = 30
RECENCY_SCORE_FAIR = 20
RECENCY_SCORE_POOR = 10
RECENCY_SCORE_DEFAULT = 5

# Authority scores for known sources
AUTHORITY_SCORES = {
    'openai': 25,
    'anthropic': 25,
    'google': 25,
    'deepmind': 25,
    'arxiv': 25,
    'mit': 25,
    'nature': 25,
    'techcrunch': 25,
    'the verge': 25,
    'towards data science': 25
}
AUTHORITY_SCORE_DEFAULT = 5

# Content scoring thresholds
CONTENT_OPTIMAL_TITLE_MIN = 5
CONTENT_OPTIMAL_TITLE_MAX = 15
CONTENT_LENGTH_EXCELLENT = 1000
CONTENT_LENGTH_GOOD = 500
CONTENT_LENGTH_FAIR = 100

# Important phrases that indicate high-value content
IMPORTANT_PHRASES = [
    'breakthrough', 'new model', 'release', 'announcing', 'launch',
    'research', 'study', 'findings', 'discovery', 'innovation'
]


class TrendScorer:
    def __init__(self):
        load_dotenv()
        self.supabase = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
    
    def score_all_articles(self, limit=100):
        """Score all articles and identify trends"""
        print("Starting trend analysis...")
        
        # Get all articles from the database (no date filter)
        response = self.supabase.table('raw_articles') \
            .select('*, sources(name, category)') \
            .order('published_at', desc=True) \
            .limit(limit) \
            .execute()
        
        articles = response.data
        
        if not articles:
            print("No articles found to score")
            return []
        
        print(f"Analyzing {len(articles)} articles...")
        
        # Calculate scores for each article
        scored_articles = []
        for article in articles:
            score = self._calculate_article_score(article)
            scored_articles.append({
                **article,
                'trend_score': score
            })
        
        # Identify trending topics across articles
        trending_topics = self._identify_trending_topics(scored_articles)
        
        # Sort articles by score (highest first)
        scored_articles.sort(key=lambda x: x['trend_score'], reverse=True)
        
        # Store top trends in database (optional - for dashboard)
        self._store_top_trends(scored_articles[:10], trending_topics)
        
        print(f"Identified {len(trending_topics)} trending topics")
        print(f"Top article score: {scored_articles[0]['trend_score'] if scored_articles else 0}")
        
        return scored_articles[:20]  # Return top 20 scored articles
    
    def _calculate_article_score(self, article):
        """Calculate trend score for a single article
        
        Total score breakdown:
        - Recency: 0-40 points (newer is better)
        - Authority: 0-30 points (trusted sources score higher)
        - Content Quality: 0-30 points (comprehensive content scores higher)
        Maximum possible score: 100 points
        """
        score = 0
        
        # 1. Recency Score (0-40 points)
        recency_score = self._calculate_recency_score(article['published_at'])
        score += recency_score
        
        # 2. Source Authority Score (0-30 points)
        authority_score = self._calculate_authority_score(article['sources']['name'])
        score += authority_score
        
        # 3. Content Quality Score (0-30 points)
        content_score = self._calculate_content_score(article)
        score += content_score
        
        logger.debug(f"Article '{article.get('title', 'Unknown')}' scored: "
                    f"recency={recency_score}, authority={authority_score}, "
                    f"content={content_score}, total={score}")
        
        return score
    
    def _calculate_recency_score(self, published_at):
        """Score based on how recent the article is
        
        Returns:
            int: Score from 0 to SCORE_RECENCY_MAX based on article age
        """
        if not published_at:
            return RECENCY_SCORE_POOR  # Give some points for articles with unknown dates
        
        try:
            # Parse published date
            if 'Z' in published_at:
                published_at = published_at.replace('Z', '+00:00')
            article_date = datetime.fromisoformat(published_at)
            
            # Calculate days since publication
            days_ago = (datetime.now().replace(tzinfo=article_date.tzinfo) - article_date).days
            
            # Score: Higher points for more recent articles
            if days_ago < RECENCY_THRESHOLD_EXCELLENT:
                return RECENCY_SCORE_EXCELLENT
            elif days_ago < RECENCY_THRESHOLD_GOOD:
                return RECENCY_SCORE_GOOD
            elif days_ago < RECENCY_THRESHOLD_FAIR:
                return RECENCY_SCORE_FAIR
            elif days_ago < RECENCY_THRESHOLD_POOR:
                return RECENCY_SCORE_POOR
            else:
                return RECENCY_SCORE_DEFAULT
                
        except Exception as e:
            logger.warning(f"Date parsing error in scoring: {e}")
            return RECENCY_SCORE_POOR  # Default score for date parsing errors
    
    def _calculate_authority_score(self, source_name):
        """Score based on source authority/reputation
        
        Args:
            source_name: Name of the content source
            
        Returns:
            int: Authority score from 0 to SCORE_AUTHORITY_MAX
        """
        source_lower = source_name.lower()
        
        for key, value in AUTHORITY_SCORES.items():
            if key in source_lower:
                return value
        
        return AUTHORITY_SCORE_DEFAULT  # Default score for unknown sources
    
    def _calculate_content_score(self, article):
        """Score based on content quality indicators
        
        Evaluates:
        - Title length (optimal range)
        - Content length (substantial articles score higher)
        - Presence of important keywords
        
        Returns:
            int: Content quality score from 0 to SCORE_CONTENT_MAX
        """
        score = 0
        
        title = article.get('title', '')
        content = article.get('content', '')
        
        # Title length (optimal 5-15 words)
        title_words = len(title.split())
        if CONTENT_OPTIMAL_TITLE_MIN <= title_words <= CONTENT_OPTIMAL_TITLE_MAX:
            score += 5
        
        # Content length (more content = likely more substantial)
        content_length = len(content)
        if content_length > CONTENT_LENGTH_EXCELLENT:
            score += 10
        elif content_length > CONTENT_LENGTH_GOOD:
            score += 5
        elif content_length > CONTENT_LENGTH_FAIR:
            score += 2
        
        # Presence of key phrases indicating importance
        text_lower = (title + ' ' + content).lower()
        for phrase in IMPORTANT_PHRASES:
            if phrase in text_lower:
                score += 2
                break  # Only count once
        
        return min(score, SCORE_CONTENT_MAX)  # Cap at maximum points
    
    def _identify_trending_topics(self, scored_articles):
        """Identify common topics across high-scoring articles"""
        # Extract keywords from top articles
        top_articles = scored_articles[:10]  # Look at top 10 articles
        
        all_words = []
        for article in top_articles:
            title = article.get('title', '')
            content = article.get('content', '')
            text = title + ' ' + content
            
            # Simple keyword extraction (improve with NLP later)
            words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
            # Filter out common stop words
            stop_words = {'this', 'that', 'with', 'from', 'have', 'been', 'will', 'their', 'what'}
            filtered_words = [w for w in words if w not in stop_words]
            all_words.extend(filtered_words)
        
        # Find most common words
        word_counts = Counter(all_words)
        trending_topics = word_counts.most_common(5)  # Top 5 trending topics
        
        return trending_topics
    
    def _store_top_trends(self, top_articles, trending_topics):
        """Store top trends in database for dashboard display"""
        try:
            # Clear all existing trends (using a proper deletion approach)
            # Get all trend IDs first, then delete them
            existing_trends = self.supabase.table('trends').select('id').execute()
            if existing_trends.data:
                trend_ids = [trend['id'] for trend in existing_trends.data]
                self.supabase.table('trends').delete().in_('id', trend_ids).execute()
            
            # Insert new trends
            trends_to_insert = []
            for i, article in enumerate(top_articles[:5]):  # Store top 5
                trend_data = {
                    'article_id': article['id'],
                    'score': article['trend_score'],
                    'rank': i + 1,
                    'trending_topic': trending_topics[i][0] if i < len(trending_topics) else 'general',
                    'created_at': datetime.now().isoformat()
                }
                trends_to_insert.append(trend_data)
            
            if trends_to_insert:
                self.supabase.table('trends').insert(trends_to_insert).execute()
                print(f"Stored {len(trends_to_insert)} trends in database")
                
        except Exception as e:
            print(f"Failed to store trends: {e}")

# Utility function to run the scorer
def run_scorer():
    scorer = TrendScorer()
    return scorer.score_all_articles()

if __name__ == "__main__":
    run_scorer()