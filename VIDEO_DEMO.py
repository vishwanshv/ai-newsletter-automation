"""
Video Demo Script - Shows all features working
Run this for your video recording!
"""
import sys
import os

print("="*80)
print("🎥 CREATORPULSE - VIDEO DEMO SCRIPT")
print("="*80)

print("\n✅ What This Demo Will Show:")
print("  1. Article fetching from RSS feeds")
print("  2. Trend analysis and scoring")
print("  3. Newsletter draft generation")
print("  4. All data visible in Streamlit dashboard")
print("\n" + "="*80)
input("\nPress ENTER to start the demo...")

# Part 1: Fetch Articles
print("\n" + "="*80)
print("PART 1: FETCHING ARTICLES FROM RSS SOURCES")
print("="*80)
from core.fetcher import run_fetcher
try:
    new_articles = run_fetcher()
    print(f"\n✅ Successfully fetched {new_articles} new articles!")
except Exception as e:
    print(f"\n⚠️  Some articles may have been fetched. Error: {e}")
    print("   (This is OK for demo - check dashboard for results)")

input("\n📊 Now check your Streamlit Dashboard (refresh if needed). Press ENTER to continue...")

# Part 2: Analyze Trends
print("\n" + "="*80)
print("PART 2: ANALYZING TRENDS & SCORING ARTICLES")
print("="*80)
from core.scorer import TrendScorer
try:
    scorer = TrendScorer()
    trends = scorer.score_all_articles()
    print(f"\n✅ Successfully analyzed and scored {len(trends)} articles!")
    print(f"   Top article score: {trends[0]['score']:.1f}/100" if trends else "")
except Exception as e:
    print(f"\n⚠️  Error during scoring: {e}")
    print("   (You can still generate drafts if articles exist)")

input("\n📊 Check 'Top Trending Articles' in your dashboard. Press ENTER to continue...")

# Part 3: Generate Newsletter
print("\n" + "="*80)
print("PART 3: GENERATING AI NEWSLETTER DRAFT")
print("="*80)
from core.draft_generator import NewsletterGenerator
try:
    generator = NewsletterGenerator()
    draft = generator.generate_draft(user_style="professional")
    
    if draft and "No articles available" not in draft:
        print("\n✅ Newsletter draft generated successfully!")
        print("\n📝 Draft Preview (first 300 characters):")
        print("-" * 80)
        print(draft[:300] + "...")
        print("-" * 80)
    else:
        print("\n⚠️  No articles available for draft generation")
        print("   Run 'Fetch Articles' and 'Analyze Trends' in dashboard first")
except Exception as e:
    print(f"\n⚠️  Error generating draft: {e}")
    print("   Try using the dashboard '📝 Generate Newsletter Draft' button instead")

input("\n📊 Check 'Newsletter Drafts' tab in dashboard. Press ENTER to continue...")

# Summary
print("\n" + "="*80)
print("🎉 DEMO COMPLETE!")
print("="*80)
print("\n✅ What You Can Show in Your Video:")
print("\n1. DASHBOARD TAB:")
print("   - Total articles count")
print("   - Active sources (6 RSS feeds)")
print("   - Today's articles")
print("   - Top trending articles with scores")
print("\n2. NEWSLETTER DRAFTS TAB:")
print("   - Generated draft with AI content")
print("   - Send via email button")
print("   - Edit and customize options")
print("\n3. ANALYTICS TAB:")
print("   - Email send tracking")
print("   - Draft acceptance rates")
print("   - Engagement metrics")
print("\n4. SOURCES TAB:")
print("   - 6 active RSS sources")
print("   - Add/edit/delete functionality")
print("   - Source status indicators")
print("\n5. STYLE TRAINER TAB:")
print("   - Upload 20+ documents")
print("   - Train personalized writing style")
print("   - Use style profile in drafts")
print("\n" + "="*80)
print("📹 START YOUR SCREEN RECORDING NOW!")
print("="*80)
print("\n🎬 Suggested Video Flow:")
print("   1. Show this terminal output (proves automation works)")
print("   2. Open Streamlit dashboard")
print("   3. Walk through each tab explaining features")
print("   4. Click 'Fetch Articles' button (show real-time)")
print("   5. Click 'Analyze Trends' button")
print("   6. Click 'Generate Newsletter' button")
print("   7. Show the generated draft")
print("   8. Explain the scheduler (08:00 daily automation)")
print("   9. Show analytics/metrics")
print("   10. Highlight time saved (2-3 hours → 20 minutes)")
print("\n✨ Key Points to Mention:")
print("   - Fully functional MVP")
print("   - 6 RSS sources (OpenAI, TechCrunch, The Verge, etc.)")
print("   - AI-powered draft generation (Groq LLM)")
print("   - Smart scoring algorithm (Recency + Authority + Content)")
print("   - Automated daily scheduling")
print("   - Writing style training")
print("   - Full analytics tracking")
print("\n" + "="*80)
print("Good luck with your submission! 🚀")
print("="*80)
