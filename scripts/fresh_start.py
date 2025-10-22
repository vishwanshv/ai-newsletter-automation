"""Complete fresh start - remove duplicates and clean database"""
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

print("\n" + "="*80)
print("FRESH START - COMPLETE CLEANUP")
print("="*80)

# Step 1: Remove duplicate sources
print("\n1. Checking for duplicate sources...")
sources = client.table('sources').select('*').execute().data

# Group by RSS URL to find duplicates
from collections import defaultdict
rss_groups = defaultdict(list)
for source in sources:
    rss_groups[source['rss_feed_url']].append(source)

duplicates_found = False
for rss_url, source_list in rss_groups.items():
    if len(source_list) > 1:
        duplicates_found = True
        print(f"\n  Duplicate found: {source_list[0]['name']}")
        print(f"    {len(source_list)} copies with RSS: {rss_url}")
        
        # Keep the first one, delete the rest
        keep = source_list[0]
        delete_ids = [s['id'] for s in source_list[1:]]
        
        print(f"    Keeping: {keep['id']}")
        print(f"    Deleting: {delete_ids}")
        
        try:
            for del_id in delete_ids:
                client.table('sources').delete().eq('id', del_id).execute()
                print(f"      ✅ Deleted {del_id}")
        except Exception as e:
            print(f"      ❌ Error: {e}")

if not duplicates_found:
    print("  ✅ No duplicates found")
else:
    print("\n  ✅ Duplicates removed!")

# Step 2: Clear trends FIRST (to avoid foreign key constraint)
print("\n2. Clearing trends table...")
try:
    trends_response = client.table('trends').select('id').execute()
    trend_ids = [t['id'] for t in trends_response.data]
    
    if trend_ids:
        client.table('trends').delete().in_('id', trend_ids).execute()
        print(f"   ✅ Cleared {len(trend_ids)} trends")
    else:
        print("   No trends to clear")
except Exception as e:
    print(f"   ⚠️  Could not clear trends: {e}")

# Step 3: Delete all articles
print("\n3. Deleting all articles (to start fresh with proper dates)...")
try:
    # Count first
    count_response = client.table('raw_articles').select('id', count='exact').execute()
    total = count_response.count or 0
    print(f"   Found {total} articles to delete")
    
    if total > 0:
        # Delete all - using a range delete is more efficient
        # Get all IDs
        all_ids_response = client.table('raw_articles').select('id').execute()
        all_ids = [a['id'] for a in all_ids_response.data]
        
        # Delete in batches
        batch_size = 100
        for i in range(0, len(all_ids), batch_size):
            batch = all_ids[i:i+batch_size]
            client.table('raw_articles').delete().in_('id', batch).execute()
            print(f"   Deleted batch {i//batch_size + 1}/{(len(all_ids)-1)//batch_size + 1}")
        
        print(f"   ✅ Deleted {total} articles")
    else:
        print("   No articles to delete")
        
except Exception as e:
    print(f"   ❌ Error: {e}")
    print("   Note: This might be a permission or network issue")

# Step 4: Clear drafts (optional)
print("\n4. Clearing old drafts...")
try:
    drafts_response = client.table('drafts').select('id').execute()
    draft_ids = [d['id'] for d in drafts_response.data]
    
    if draft_ids:
        client.table('drafts').delete().in_('id', draft_ids).execute()
        print(f"   ✅ Cleared {len(draft_ids)} drafts")
    else:
        print("   No drafts to clear")
except Exception as e:
    print(f"   ⚠️  Could not clear drafts: {e}")

# Step 5: Show final state
print("\n" + "="*80)
print("FINAL STATE")
print("="*80)

sources = client.table('sources').select('*').execute().data
print(f"\nSources: {len(sources)}")
for s in sources:
    print(f"  - {s['name']:<30} (Active: {s['is_active']})")

try:
    articles_count = client.table('raw_articles').select('id', count='exact').execute().count
    print(f"\nArticles: {articles_count}")
except:
    print("\nArticles: Could not count")

print("\n" + "="*80)
print("✅ CLEANUP COMPLETE!")
print("="*80)
print("\nNext steps:")
print("1. Refresh your Streamlit app (F5)")
print("2. Go to Sources tab - you should see unique sources only")
print("3. Click '🔄 Fetch Latest Articles'")
print("4. Wait for fetch to complete")
print("5. Click '🧠 Analyze Trends'")
print("6. Click '📝 Generate Newsletter Draft'")
print("\nYou should now see diverse articles from different sources!")
