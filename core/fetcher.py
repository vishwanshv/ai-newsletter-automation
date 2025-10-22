# core/fetcher.py
import hashlib
import feedparser
from datetime import datetime, timedelta
from supabase import create_client
import os
from dotenv import load_dotenv
import logging
from urllib.parse import urlparse
import ssl
import certifi

# Fetcher configuration constants
DEFAULT_FETCH_DAYS_BACK = 7
LOG_FILE_NAME = 'fetcher.log'


class RSSFetcher:
    def __init__(self):
        load_dotenv()
        
        # Configure SSL globally for feedparser (uses urllib internally)
        # This fixes SSL certificate verification issues on Windows
        ssl._create_default_https_context = ssl._create_unverified_context
        
        self.supabase = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
        # Configure logging
        logs_dir = os.path.join(os.getcwd(), 'logs')
        os.makedirs(logs_dir, exist_ok=True)
        
        self.logger = logging.getLogger('fetcher')
        self.logger.setLevel(logging.INFO)
        
        # Only add handler if not already present
        if not self.logger.handlers:
            fh = logging.FileHandler(os.path.join(logs_dir, LOG_FILE_NAME))
            fh.setLevel(logging.INFO)
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            fh.setFormatter(formatter)
            self.logger.addHandler(fh)
    
    def _generate_hash(self, url):
        """Generate MD5 hash for URL deduplication"""
        return hashlib.md5(url.encode('utf-8')).hexdigest()
    
    def fetch_all_sources(self, days_back=DEFAULT_FETCH_DAYS_BACK):
        """Fetch only recent articles from active sources
        
        Args:
            days_back: Number of days to look back for articles
            
        Returns:
            int: Total number of new articles fetched
        """
        self.logger.info(f"Starting optimized RSS fetch (looking back {days_back} days)")
        print("🔄 Starting optimized RSS fetch...")
        
        # Get all active sources
        response = self.supabase.table('sources').select('*').eq('is_active', True).execute()
        sources = response.data
        
        if not sources:
            print("❌ No active sources found")
            return 0
        
        print(f"📡 Found {len(sources)} active sources")
        
        total_new_articles = 0
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for source in sources:
            try:
                # Basic validation of source before fetching
                if not self._is_valid_source(source):
                    msg = f"Skipping suspicious source: {source.get('name')} ({source.get('rss_feed_url')})"
                    print(msg)
                    self.logger.warning(msg)
                    continue

                new_articles = self._fetch_source_optimized(source, cutoff_date)
                total_new_articles += new_articles
                if new_articles > 0:
                    print(f"✅ {source['name']}: {new_articles} new articles")
                    self.logger.info(f"Inserted {new_articles} articles for source={source.get('name')}")
                else:
                    print(f"⏭️  {source['name']}: No new articles")
            except Exception as e:
                error_msg = f"Failed to fetch {source['name']}: {str(e)}"
                print(f"❌ {error_msg}")
                self.logger.error(error_msg, exc_info=True)
                continue
        
        print(f"🎉 Fetch completed! {total_new_articles} total new articles")
        return total_new_articles
    
    def _fetch_source_optimized(self, source, cutoff_date):
        """Fetch only recent articles from a single source"""
        new_articles_count = 0
        
        # Parse RSS feed (SSL configured globally in __init__)
        feed = feedparser.parse(source['rss_feed_url'], agent='Mozilla/5.0')
        
        # Check for critical parsing errors (allow minor warnings)
        if feed.bozo and hasattr(feed.bozo_exception, '__class__'):
            exception_type = feed.bozo_exception.__class__.__name__
            # Only fail on critical errors, not on minor XML issues
            if exception_type in ['URLError', 'HTTPError']:
                raise Exception(f"RSS parsing error: {feed.bozo_exception}")
            else:
                # Log warning but continue (minor XML formatting issues are common)
                self.logger.warning(f"Minor RSS parsing issue for {source['name']}: {feed.bozo_exception}")
        
        print(f"   📖 Checking {len(feed.entries)} entries from {source['name']}...")
        
        for entry in feed.entries:
            try:
                # Get article URL
                article_url = entry.get('link') or entry.get('id')
                if not article_url:
                    continue
                
                # Check if article is recent enough
                # Use published_parsed (struct_time) if available, fall back to published (string)
                article_date = self._parse_date(entry.get('published_parsed') or entry.get('published'))
                if not self._is_recent_enough(article_date, cutoff_date):
                    continue  # Skip old articles
                
                # Check for duplicate
                url_hash = self._generate_hash(article_url)
                existing = self.supabase.table('raw_articles').select('id').eq('unique_hash', url_hash).execute()
                if existing.data:
                    continue  # Skip duplicate
                
                # Insert new article
                article_data = {
                    'source_id': source['id'],
                    'title': entry.get('title', 'No Title'),
                    'url': article_url,
                    'content': entry.get('summary') or entry.get('description', ''),
                    'published_at': article_date,
                    'unique_hash': url_hash
                }
                
                response = self.supabase.table('raw_articles').insert(article_data).execute()
                if response.data:
                    new_articles_count += 1
                    # Log insertion
                    self.logger.info(f"Inserted article for source={source.get('name')} url={article_url}")
                    
            except KeyError as e:
                err = f"Missing required field in article from {source.get('name')}: {str(e)}"
                print(f"⚠️  {err}")
                self.logger.warning(err)
                continue
            except Exception as e:
                err = f"Failed to process article from {source.get('name')}: {str(e)}"
                print(f"⚠️  {err}")
                self.logger.error(err, exc_info=True)
                continue
        
        return new_articles_count

    def _is_valid_source(self, source):
        """Basic validation to avoid processing test/misconfigured sources.

        Rules:
        - rss_feed_url must start with http/https
        - rss_feed_url hostname should contain part of the source URL hostname when available
        - skip sources with 'test' or 'example' in name (likely test data)
        """
        rss = (source.get('rss_feed_url') or '')
        name = (source.get('name') or '').lower()
        if not rss or not rss.startswith(('http://', 'https://')):
            return False
        # Skip suspicious test source names (but allow legitimate sources like OpenAI)
        if 'test' in name or 'example' in name:
            return False

        # If source['url'] exists, ensure rss host contains it
        src_url = source.get('url') or ''
        try:
            rss_host = urlparse(rss).hostname or ''
            src_host = urlparse(src_url).hostname or ''
            if src_host and src_host not in rss_host:
                # Allow if rss_host contains src_host or vice-versa; otherwise warn but allow
                # We'll return True but log a warning
                self.logger.warning(f"RSS host '{rss_host}' does not match source url host '{src_host}' for source {name}")
        except Exception:
            # If parsing fails, be conservative and skip
            return False

        return True
    
    def _is_recent_enough(self, article_date, cutoff_date):
        """Check if article is within our date range"""
        if not article_date:
            return False
        
        try:
            if 'Z' in article_date:
                article_date = article_date.replace('Z', '+00:00')
            article_datetime = datetime.fromisoformat(article_date)
            return article_datetime >= cutoff_date
        except:
            return False
    
    def _parse_date(self, date_string):
        """Parse various date formats from RSS feeds
        
        Args:
            date_string: Date string from RSS feed entry
            
        Returns:
            ISO format date string or None
        """
        if not date_string:
            return None
        
        try:
            # feedparser provides parsed dates in struct_time format
            # If it's already a time.struct_time, convert directly
            from time import struct_time, mktime
            if isinstance(date_string, struct_time):
                return datetime.utcfromtimestamp(mktime(date_string)).isoformat()
            
            # Otherwise try to parse the string
            from dateutil import parser as date_parser
            parsed = date_parser.parse(date_string)
            return parsed.isoformat()
        except Exception as e:
            self.logger.warning(f"Failed to parse date '{date_string}': {e}")
            return None

# Utility function to run the fetcher
def run_fetcher(days_back=DEFAULT_FETCH_DAYS_BACK):
    """Run the RSS fetcher
    
    Args:
        days_back: Number of days to look back for articles
        
    Returns:
        int: Number of new articles fetched
    """
    fetcher = RSSFetcher()
    return fetcher.fetch_all_sources(days_back=days_back)

if __name__ == "__main__":
    run_fetcher()