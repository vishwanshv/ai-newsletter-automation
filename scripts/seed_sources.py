import os
import sys
from supabase import create_client
from dotenv import load_dotenv

# Add the project root to Python path to properly import models
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from models.source import NEWS_SOURCES

def main():
    print("🚀 Starting sources seeding...")
    
    # 1. Load environment variables
    load_dotenv()
    
    # 2. Initialize Supabase client
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_KEY')
    
    if not supabase_url or not supabase_key:
        print("❌ Error: SUPABASE_URL and SUPABASE_KEY must be set in .env file")
        return
    
    supabase = create_client(supabase_url, supabase_key)
    
    # 3. Flatten the nested NEWS_SOURCES structure
    sources_to_insert = []
    for category, category_data in NEWS_SOURCES.items():
        for source in category_data['sources']:
            sources_to_insert.append({
                'name': source['name'],
                'url': source['url'],
                'rss_feed_url': source['rss'],
                'description': source['description'],
                'category': category,
                'is_active': True
            })
    
    print(f"📝 Found {len(sources_to_insert)} sources to insert...")
    
    # 4. Insert sources with conflict handling
    inserted_count = 0
    skipped_count = 0
    
    for source in sources_to_insert:
        try:
            # Try to insert, but skip if rss_feed_url already exists
            response = supabase.table('sources').insert(source).execute()
            
            if response.data:
                print(f"✅ Added: {source['name']}")
                inserted_count += 1
            else:
                print(f"⏭️  Skipped (likely duplicate): {source['name']}")
                skipped_count += 1
                
        except Exception as e:
            print(f"❌ Error inserting {source['name']}: {str(e)}")
            skipped_count += 1
    
    # 5. Final summary
    print(f"\n🎉 Seeding completed!")
    print(f"📊 Results: {inserted_count} inserted, {skipped_count} skipped/errors")
    
    # 6. Verify total count in database
    try:
        response = supabase.table('sources').select('*', count='exact').execute()
        print(f"📈 Total sources in database: {len(response.data)}")
    except Exception as e:
        print(f"⚠️  Could not verify final count: {e}")

if __name__ == "__main__":
    main()