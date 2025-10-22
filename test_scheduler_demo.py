"""
Quick scheduler test - runs all scheduler jobs immediately for demo purposes
"""
from core.scheduler import CreatorPulseScheduler
import time

def test_scheduler():
    scheduler = CreatorPulseScheduler()
    
    print("="*80)
    print("CREATORPULSE SCHEDULER - QUICK TEST")
    print("="*80)
    
    print("\n1️⃣  Testing Article Fetch Job...")
    print("-" * 80)
    try:
        scheduler.fetch_articles_job()
        print("✅ Article fetch completed successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n2️⃣  Testing Trend Analysis Job...")
    print("-" * 80)
    try:
        scheduler.analyze_trends_job()
        print("✅ Trend analysis completed successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n3️⃣  Testing Newsletter Generation & Send Job...")
    print("-" * 80)
    try:
        scheduler.daily_newsletter_job()
        print("✅ Newsletter generated and sent successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "="*80)
    print("SCHEDULER TEST COMPLETE!")
    print("="*80)
    print("\n📝 Check your email for the newsletter!")
    print("📊 Check the Dashboard for updated stats!")
    print("📁 Check logs/creatorpulse.log for details!")

if __name__ == "__main__":
    test_scheduler()
