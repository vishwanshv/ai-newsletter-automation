"""
Safe maintenance script to list or delete articles whose source name contains 'openai'.
Usage:
    python scripts/clean_openai_articles.py --list
    python scripts/clean_openai_articles.py --delete  # BE CAREFUL

This script will print a summary and requires SUPABASE_URL and SUPABASE_KEY in your .env
"""
import os
import argparse
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument('--delete', action='store_true', help='Delete matching articles (use with caution)')
args = parser.parse_args()

url = os.getenv('SUPABASE_URL')
key = os.getenv('SUPABASE_KEY')
if not url or not key:
    print('Please set SUPABASE_URL and SUPABASE_KEY in your environment')
    raise SystemExit(1)

client = create_client(url, key)

# Find sources with name matching 'openai'
sources = client.table('sources').select('*').ilike('name', '%openai%').execute().data
if not sources:
    print('No sources with name containing "openai" found.')
else:
    print(f"Found {len(sources)} sources matching 'openai': {[s['name'] for s in sources]}")

# Find articles linked to those sources
articles = []
for s in sources:
    rows = client.table('raw_articles').select('*').eq('source_id', s['id']).execute().data
    print(f"Source {s['name']} -> {len(rows)} articles")
    articles.extend(rows)

print(f"Total matching articles: {len(articles)}")

if args.delete and articles:
    confirm = input('Type DELETE to confirm removal of these articles: ')
    if confirm == 'DELETE':
        ids = [a['id'] for a in articles]
        print(f'Deleting {len(ids)} articles...')
        client.table('raw_articles').delete().in_('id', ids).execute()
        print('Delete completed')
    else:
        print('Aborted by user')
else:
    for a in articles[:50]:
        print(a.get('id'), a.get('title'), a.get('url'))

print('Done')
