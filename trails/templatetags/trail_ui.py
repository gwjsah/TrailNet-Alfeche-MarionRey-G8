"""Read-only template helpers that shape existing data for the UI.

The dashboard needs "all trails + active hazards" and a mixed activity feed,
which no existing view passes in. These tags only READ the existing models;
no views, routes, models or auth code were changed. If you would rather feed
this data from the views, move the bodies of these functions there and pass
the results into the template context under the same names.
"""
from datetime import timedelta

from django import template
from django.db.models import Avg, Count, Prefetch

from ..models import HazardReport, Trail, TrailReview

register = template.Library()

ACTIVE = [HazardReport.Status.PENDING, HazardReport.Status.VERIFIED]


@register.simple_tag
def trail_board():
    """Every trail with its active (Pending/Verified) hazards. Problem trails sort first."""
    active = HazardReport.objects.filter(status__in=ACTIVE).only('id', 'trail_id', 'status', 'hazard_type')
    rows = []
    for trail in Trail.objects.prefetch_related(Prefetch('hazard_reports', active, to_attr='active_hazards')):
        pending = sum(h.status == HazardReport.Status.PENDING for h in trail.active_hazards)
        rows.append({
            'trail': trail,
            'pending': pending,
            'verified': len(trail.active_hazards) - pending,
            'types': sorted({h.hazard_type for h in trail.active_hazards}),
        })
    # False sorts before True, so "not Open" trails come first
    rows.sort(key=lambda r: (r['trail'].status == Trail.Status.OPEN, r['trail'].name))
    return rows


@register.simple_tag
def activity_feed(limit=10):
    """Newest events first. Each event names its own partial, so a new event type
    (personal best, new ride...) is one new template plus one block below."""
    events = []

    for review in TrailReview.objects.select_related('user', 'trail').order_by('-updated_at')[:limit]:
        edited = review.updated_at - review.created_at > timedelta(minutes=1)
        events.append({
            'kind': 'review_updated' if edited else 'review_new',
            'when': review.updated_at,
            'review': review,
        })

    # Dismissed and Resolved hazards stay out of the public feed
    reports = HazardReport.objects.filter(status__in=ACTIVE).select_related('reported_by', 'trail')
    for hazard in reports.order_by('-reported_at')[:limit]:
        events.append({'kind': 'hazard_reported', 'when': hazard.reported_at, 'hazard': hazard})

    events.sort(key=lambda e: e['when'], reverse=True)
    for event in events:
        event['template'] = f"partials/activity/_{event['kind']}.html"
    return events[:limit]


@register.filter
def avg_rating(trail):
    """Average star rating for a trail, or None when it has no reviews."""
    if hasattr(trail, 'avg_rating'):
        return trail.avg_rating
    return trail.reviews.aggregate(avg=Avg('rating'))['avg']


@register.simple_tag
def rating_distribution(trail):
    """Review counts for 5..1 stars, shaped for <progress> bars."""
    counts = dict(trail.reviews.values_list('rating').annotate(n=Count('id')))
    rows = [{'stars': s, 'count': counts.get(s, 0)} for s in range(5, 0, -1)]
    return {'rows': rows, 'max': max((r['count'] for r in rows), default=0) or 1}
