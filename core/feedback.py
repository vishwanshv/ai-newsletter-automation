"""Feedback helpers for CreatorPulse MVP.

Provides a small API to record draft reviews (accepted/rejected) which the dashboard will call.
"""
from datetime import datetime
from core.analytics import recorder as analytics_recorder


def record_draft_review(draft_id, user_id=None, accepted=True, review_time_seconds=None, notes=None):
    payload = {
        'draft_id': draft_id,
        'user_id': user_id,
        'accepted': bool(accepted),
        'review_time_seconds': review_time_seconds,
        'notes': notes
    }
    return analytics_recorder.record_event('draft_reviewed', payload)
