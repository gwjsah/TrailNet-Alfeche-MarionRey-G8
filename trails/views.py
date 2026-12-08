from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from events.models import RideEvent

from .forms import HazardForm, ReviewForm, TrailForm
from .models import HazardReport, Trail, TrailReview

User = get_user_model()
manager_required = role_required(User.ROLE_STEWARD, User.ROLE_ADMIN)


def home(request):
    """Public landing page for visitors; authenticated users go straight to dashboard."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    trails = Trail.objects.annotate(avg_rating=Avg('reviews__rating')).order_by('name')[:6]
    return render(request, 'landing.html', {
        'trails': trails,
        'trail_count': Trail.objects.count(),
        'review_count': TrailReview.objects.count(),
        'upcoming_rides': RideEvent.objects.filter(meeting_datetime__gte=timezone.now()).count(),
        'active_hazards': HazardReport.objects.filter(
            status__in=[HazardReport.Status.PENDING, HazardReport.Status.VERIFIED]
        ).count(),
    })


def trail_list(request):
    q = request.GET.get('q', '').strip()
    difficulty = request.GET.get('difficulty', '')
    status = request.GET.get('status', '')

    trails = Trail.objects.select_related('created_by').annotate(avg_rating=Avg('reviews__rating'))
    if q:
        trails = trails.filter(Q(name__icontains=q) | Q(location_name__icontains=q))
    if difficulty:
        trails = trails.filter(difficulty_level=difficulty)
    if status:
        trails = trails.filter(status=status)

    return render(request, 'trails/trail_list.html', {
        'trails': trails,
        'q': q,
        'difficulty': difficulty,
        'status': status,
        'difficulties': Trail.Difficulty.choices,
        'statuses': Trail.Status.choices,
        'filtered': bool(q or difficulty or status),
    })


def trail_detail(request, pk):
    trail = get_object_or_404(Trail, pk=pk)
    reviews = trail.reviews.select_related('user')
    my_review = reviews.filter(user=request.user).first() if request.user.is_authenticated else None
    return render(request, 'trails/trail_detail.html', {
        'trail': trail,
        'reviews': reviews,
        'avg_rating': reviews.aggregate(avg=Avg('rating'))['avg'],
        'my_review': my_review,
        'hazards': trail.hazard_reports.exclude(status=HazardReport.Status.DISMISSED).select_related('reported_by')[:10],
        'status_choices': HazardReport.Status.choices,
    })


@manager_required
def trail_create(request):
    form = TrailForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            with transaction.atomic():
                trail = form.save(commit=False)
                trail.created_by = request.user
                trail.save()
            messages.success(request, f'Trail "{trail.name}" was added.')
            return redirect(trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/trail_form.html', {'form': form, 'title': 'Add New Trail'})


@manager_required
def trail_update(request, pk):
    trail = get_object_or_404(Trail, pk=pk)
    form = TrailForm(request.POST or None, instance=trail)
    if request.method == 'POST':
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, f'Trail "{trail.name}" was updated.')
            return redirect(trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/trail_form.html', {'form': form, 'title': f'Edit {trail.name}', 'trail': trail})


@manager_required
def trail_delete(request, pk):
    trail = get_object_or_404(Trail, pk=pk)
    if request.method == 'POST':
        with transaction.atomic():
            trail.delete()
        messages.success(request, f'Trail "{trail.name}" was deleted.')
        return redirect('trails:list')
    return render(request, 'trails/trail_confirm_delete.html', {'trail': trail})


# --- Reviews and hazard reports ---

def _denied(request):
    return render(request, 'accounts/access_denied.html', status=403)


def _back(request, trail):
    """Redirect to ?next (same host only) or the trail page."""
    nxt = request.POST.get('next', '')
    if nxt and url_has_allowed_host_and_scheme(
        nxt,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(nxt)
    return redirect(trail)


@login_required
def review_create(request, trail_pk):
    trail = get_object_or_404(Trail, pk=trail_pk)
    existing = TrailReview.objects.filter(trail=trail, user=request.user).first()
    if existing:  # BR-11: one review per user per trail
        messages.info(request, 'You already reviewed this trail. You can edit your review instead.')
        return redirect('trails:review_update', pk=existing.pk)
    form = ReviewForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            review = form.save(commit=False)
            review.trail, review.user = trail, request.user
            try:
                with transaction.atomic():
                    review.save()
            except IntegrityError:
                messages.error(request, 'You already reviewed this trail.')
                return redirect(trail)
            messages.success(request, 'Your review was posted.')
            return redirect(trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/review_form.html', {'form': form, 'trail': trail, 'title': f'Review {trail.name}'})


@login_required
def review_update(request, pk):
    review = get_object_or_404(TrailReview, pk=pk)
    if review.user != request.user:
        return _denied(request)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == 'POST':
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, 'Your review was updated.')
            return redirect(review.trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/review_form.html', {'form': form, 'trail': review.trail, 'title': f'Edit your review of {review.trail.name}'})


@require_POST
@login_required
def review_delete(request, pk):
    review = get_object_or_404(TrailReview, pk=pk)
    if review.user != request.user and not request.user.can_manage_trails():
        return _denied(request)
    with transaction.atomic():
        review.delete()
    messages.success(request, 'Review deleted.')
    return _back(request, review.trail)


@login_required
def hazard_create(request, trail_pk):
    trail = get_object_or_404(Trail, pk=trail_pk)
    form = HazardForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            with transaction.atomic():
                report = form.save(commit=False)
                report.trail, report.reported_by = trail, request.user
                report.save()
            messages.success(request, 'Hazard report submitted. A steward will review it.')
            return redirect(trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/hazard_form.html', {'form': form, 'trail': trail, 'title': f'Report a hazard on {trail.name}'})


@login_required
def hazard_update(request, pk):
    report = get_object_or_404(HazardReport, pk=pk)
    if report.reported_by != request.user:
        return _denied(request)
    if report.status != HazardReport.Status.PENDING:  # BR-13: locked once reviewed
        messages.error(request, 'Only pending reports can be edited.')
        return redirect(report.trail)
    form = HazardForm(request.POST or None, instance=report)
    if request.method == 'POST':
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, 'Hazard report updated.')
            return redirect(report.trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/hazard_form.html', {'form': form, 'trail': report.trail, 'title': 'Edit hazard report'})


@require_POST
@login_required
def hazard_delete(request, pk):
    report = get_object_or_404(HazardReport, pk=pk)
    if not request.user.can_manage_trails():
        if report.reported_by != request.user:
            return _denied(request)
        if report.status != HazardReport.Status.PENDING:
            messages.error(request, 'Only pending reports can be deleted.')
            return redirect(report.trail)
    with transaction.atomic():
        report.delete()
    messages.success(request, 'Hazard report deleted.')
    return _back(request, report.trail)


@require_POST
@manager_required
def hazard_status(request, pk):
    report = get_object_or_404(HazardReport, pk=pk)
    status = request.POST.get('status')
    if status in HazardReport.Status.values:
        with transaction.atomic():
            report.status = status
            report.save(update_fields=['status'])
        messages.success(request, f'Report marked {status}.')
    else:
        messages.error(request, 'Invalid status.')
    return _back(request, report.trail)
