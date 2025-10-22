import json
from datetime import datetime, timedelta
import os

OUT = os.path.join(os.getcwd(), 'data', 'analytics_events.jsonl')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

now = datetime.utcnow()

events = []
# Create 6 draft_generated events with articles_used lists
for i in range(6):
    ev = {
        'event_type': 'draft_generated',
        'payload': {
            'draft_id': f'draft_{i+1}',
            # simulate article ids
            'articles_used': [f'a{(i%3)+1}', f'a{((i+1)%4)+1}']
        },
        'timestamp': (now - timedelta(days=i)).isoformat()
    }
    events.append(ev)

# Create some review events
for i in range(4):
    ev = {
        'event_type': 'draft_reviewed',
        'payload': {
            'draft_id': f'draft_{i+1}',
            'accepted': i % 2 == 0,
            'review_time_seconds': 30 + i*10
        },
        'timestamp': (now - timedelta(days=i)).isoformat()
    }
    events.append(ev)

# Create some send events
for i in range(3):
    ev = {
        'event_type': 'email_sent',
        'payload': {
            'newsletter_id': f'n{i+1}',
            'sent_count': 120 + i*10
        },
        'timestamp': (now - timedelta(days=i)).isoformat()
    }
    events.append(ev)

# Append to local JSONL
with open(OUT, 'a', encoding='utf-8') as f:
    for e in events:
        f.write(json.dumps(e) + '\n')

print('Seeded', len(events), 'events to', OUT)
