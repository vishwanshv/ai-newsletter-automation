from core.draft_generator import NewsletterGenerator
from core.scorer import TrendScorer

print('Re-running scorer...')
TrendScorer().score_all_articles(limit=100)

g = NewsletterGenerator()
selected = g._get_top_articles(5)
print('Selected article sources:')
for a in selected:
    print((a.get('sources') or {}).get('name'), '-', (a.get('title') or '')[:80])

# Also print count per source in the selection
from collections import Counter
c = Counter()
for a in selected:
    c[(a.get('sources') or {}).get('name','unknown')] += 1
print('\nSelection counts:', c)
