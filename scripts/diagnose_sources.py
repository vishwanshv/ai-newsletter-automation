from supabase import create_client
import os
from dotenv import load_dotenv
from collections import Counter
load_dotenv()
url=os.getenv('SUPABASE_URL')
key=os.getenv('SUPABASE_KEY')
if not url or not key:
    print('No SUPABASE_URL or KEY')
    raise SystemExit(0)
client=create_client(url,key)
# 1) Source distribution in raw_articles (recent 500)
rows=client.table('raw_articles').select('id, title, sources(name)').order('published_at', desc=True).limit(500).execute().data
c=Counter()
for r in rows:
    name=(r.get('sources') or {}).get('name','unknown')
    c[name]+=1
print('Top sources in raw_articles (recent 500):')
for k,v in c.most_common(10):
    print(k, v)

# 2) Trends rows
try:
    trends = client.table('trends').select('rank, score, trending_topic, raw_articles(title, id, sources(name))').order('rank').limit(10).execute().data
    print('\nTrends:')
    for t in trends:
        ra = t.get('raw_articles') or {}
        print(t.get('rank'), t.get('score'), t.get('trending_topic'), ra.get('title'), (ra.get('sources') or {}).get('name'))
except Exception as e:
    print('Failed reading trends:', e)

# 3) Recent drafts and their article IDs
drafts = client.table('drafts').select('*').order('generated_at', desc=True).limit(5).execute().data
print('\nRecent drafts:')
for d in drafts:
    print(d.get('id'), d.get('generated_at'), d.get('articles_used'))
