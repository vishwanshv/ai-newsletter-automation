"""
Automated scheduling system for CreatorPulse
Handles daily newsletter generation and delivery at 08:00 local time
"""
import os
import schedule
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv
import threading

from core.fetcher import run_fetcher
from core.scorer import TrendScorer
from core.draft_generator import NewsletterGenerator
from core.email_sender import EmailSender
from core.analytics import recorder as analytics_recorder


class CreatorPulseScheduler:
    def __init__(self):
        load_dotenv()
        self.is_running = False
        self.scheduler_thread = None

    def start_scheduler(self):
        """Start the automated scheduler"""
        if self.is_running:
            print("Scheduler is already running")
            return

        self.is_running = True

        # Write status to file
        self._write_status_file("RUNNING")

        # Schedule daily newsletter generation and sending at 08:00
        schedule.every().day.at("08:00").do(self.daily_newsletter_job)

        # Schedule article fetching every 6 hours
        schedule.every(6).hours.do(self.fetch_articles_job)

        # Schedule trend analysis every 12 hours
        schedule.every(12).hours.do(self.analyze_trends_job)

        print("CreatorPulse Scheduler started!")
        print("Daily newsletter at 08:00")
        print("Article fetching every 6 hours")
        print("Trend analysis every 12 hours")
        # After starting, check if we started after today's 08:00 and the daily
        # newsletter hasn't been sent yet. If so, run it once immediately.
        try:
            self._run_missed_daily_if_needed()
        except Exception as e:
            print(f"Warning: missed-run check failed: {e}")

        # Start scheduler in background thread
        self.scheduler_thread = threading.Thread(target=self._run_scheduler)
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()

    def stop_scheduler(self):
        """Stop the automated scheduler"""
        self.is_running = False
        schedule.clear()
        self._write_status_file("STOPPED")
        print("Scheduler stopped")

    def _run_scheduler(self):
        """Run the scheduler loop"""
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                print(f"Scheduler error: {e}")
                time.sleep(60)

    def daily_newsletter_job(self):
        """Daily newsletter generation and sending job"""
        print(f"Starting daily newsletter job at {datetime.now()}")

        try:
            # 1. Fetch latest articles
            print("Fetching latest articles...")
            new_articles = run_fetcher()
            print(f"Fetched {new_articles} new articles")

            # 2. Analyze trends
            print("Analyzing trends...")
            scorer = TrendScorer()
            trends = scorer.score_all_articles()
            print(f"Analyzed {len(trends)} articles for trends")

            # 3. Generate newsletter draft
            print("Generating newsletter draft...")
            generator = NewsletterGenerator()

            # Try to use user's style profile if available
            user_style_profile_id = os.getenv('CP_USER_STYLE_PROFILE_ID')
            draft_content = generator.generate_draft(
                user_style="professional",
                style_profile_id=user_style_profile_id
            )

            if not draft_content or "No articles available" in draft_content:
                print("No articles available for newsletter generation")
                return

            print("Newsletter draft generated")

            # 4. Send newsletter
            print("Sending newsletter...")
            sender = EmailSender()

            # Extract subject from draft
            subject = self._extract_subject(draft_content)

            sent_count = sender.send_newsletter(draft_content, subject)
            print(f"Newsletter sent to {sent_count} subscribers")

            # 5. Record analytics
            analytics_recorder.record_event('daily_newsletter_sent', {
                'articles_fetched': new_articles,
                'trends_analyzed': len(trends),
                'subscribers_reached': sent_count,
                'timestamp': datetime.now().isoformat()
            })

            print("Daily newsletter job completed successfully!")

        except Exception as e:
            print(f"Daily newsletter job failed: {e}")
            analytics_recorder.record_event('daily_newsletter_failed', {
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })

    def fetch_articles_job(self):
        """Regular article fetching job"""
        print(f"Starting article fetch job at {datetime.now()}")

        try:
            new_articles = run_fetcher()
            print(f"Article fetch job completed: {new_articles} new articles")

            analytics_recorder.record_event('articles_fetched', {
                'new_articles_count': new_articles,
                'timestamp': datetime.now().isoformat()
            })

        except Exception as e:
            print(f"Article fetch job failed: {e}")

    def analyze_trends_job(self):
        """Regular trend analysis job"""
        print(f"Starting trend analysis job at {datetime.now()}")

        try:
            scorer = TrendScorer()
            trends = scorer.score_all_articles()
            print(f"Trend analysis job completed: {len(trends)} articles analyzed")

            analytics_recorder.record_event('trends_analyzed', {
                'articles_analyzed': len(trends),
                'timestamp': datetime.now().isoformat()
            })

        except Exception as e:
            print(f"Trend analysis job failed: {e}")

    def _extract_subject(self, draft_content):
        """Extract subject from draft content"""
        lines = draft_content.split('\n')
        for line in lines:
            if line.strip().startswith('Subject:') or line.strip().startswith('#'):
                subject = line.replace('Subject:', '').replace('#', '').strip()
                if subject and len(subject) > 10:
                    return subject[:50]
        return f"CreatorPulse Newsletter - {datetime.now().strftime('%B %d, %Y')}"

    def _write_status_file(self, status):
        """Write scheduler status to file"""
        try:
            with open("scheduler_status.txt", "w") as f:
                f.write(status)
        except Exception:
            pass  # Ignore file write errors

    def _run_missed_daily_if_needed(self):
        """If scheduler starts after 08:00 and today's newsletter wasn't sent, run it once.

        This helps recover when the machine was off at 08:00.
        Uses analytics recorder local events to determine if 'daily_newsletter_sent' exists for today.
        """
        try:
            # Only consider running the missed job if current local time is after 08:00
            now = datetime.now()
            target_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
            if now <= target_time:
                return  # it's not past 08:00 yet

            # Check analytics events for today's send
            try:
                events = analytics_recorder.fetch_local_events()
            except Exception:
                events = []

            today_iso = now.date().isoformat()
            for ev in events:
                if ev.get('event_type') == 'daily_newsletter_sent':
                    ts = ev.get('timestamp')
                    if not ts:
                        continue
                    try:
                        ev_date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date().isoformat()
                    except Exception:
                        continue
                    if ev_date == today_iso:
                        # Already sent today
                        return

            # If we reach here, today's newsletter hasn't been sent — run it once
            print("Missed today's scheduled 08:00 run — executing now...")
            # Run in a separate thread so start_scheduler doesn't block
            threading.Thread(target=self.daily_newsletter_job, daemon=True).start()
        except Exception as e:
            print(f"Error in missed-run detection: {e}")

    def get_next_run_times(self):
        """Get next scheduled run times"""
        jobs = schedule.get_jobs()
        next_runs = {}

        for job in jobs:
            next_run = job.next_run
            if next_run:
                next_runs[job.job_func.__name__] = next_run.strftime('%Y-%m-%d %H:%M:%S')

        return next_runs

    def run_manual_newsletter(self):
        """Manually trigger newsletter generation and sending"""
        print("Running manual newsletter job...")
        self.daily_newsletter_job()


# Global scheduler instance
scheduler = CreatorPulseScheduler()

def start_automation():
    """Start the automated scheduler"""
    scheduler.start_scheduler()

def stop_automation():
    """Stop the automated scheduler"""
    scheduler.stop_scheduler()

def get_scheduler_status():
    """Get current scheduler status"""
    return {
        'is_running': scheduler.is_running,
        'next_runs': scheduler.get_next_run_times()
    }


if __name__ == "__main__":
    # Test the scheduler
    print("Testing CreatorPulse Scheduler...")

    # Start scheduler
    scheduler.start_scheduler()

    # Show next run times
    print("\nNext scheduled runs:")
    next_runs = scheduler.get_next_run_times()
    for job, next_run in next_runs.items():
        print(f"  {job}: {next_run}")

    # Test manual newsletter (uncomment to test)
    # scheduler.run_manual_newsletter()

    # Keep running for testing
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nStopping scheduler...")
        scheduler.stop_scheduler()
