from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from trails.models import HazardReport, TrailReview

from .decorators import role_required
from .forms import ProfileUpdateForm, RiderRegistrationForm

User = get_user_model()


def _rate_limit_key(request, scope):
    ip = request.META.get('REMOTE_ADDR', 'unknown')
    return f'rl:{scope}:{ip}'


def _is_rate_limited(request, scope, limit, window=300):
    key = _rate_limit_key(request, scope)
    if cache.add(key, 1, timeout=window):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=window)
        return False
    return count > limit


def register_view(request):
    """Handle new user registration with validation and hashed password storage."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = RiderRegistrationForm(request.POST)
        if _is_rate_limited(request, 'register', limit=10):
            messages.error(request, 'Too many registration attempts. Please wait a few minutes.')
            return render(request, 'accounts/register.html', {'form': form}, status=429)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Account created successfully! You can now log in with your credentials.',
            )
            return redirect('accounts:login')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = RiderRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Authenticate a user and start a session, showing clear errors on failure."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if _is_rate_limited(request, 'login', limit=15):
            messages.error(request, 'Too many login attempts. Please wait a few minutes.')
            return render(
                request,
                'accounts/login.html',
                {'form': form, 'next': request.POST.get('next', '')},
                status=429,
            )
        if form.is_valid():
            cache.delete(_rate_limit_key(request, 'login'))
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')

            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('accounts:dashboard_redirect')
        messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = AuthenticationForm(request)

    return render(
        request,
        'accounts/login.html',
        {'form': form, 'next': request.GET.get('next', '')},
    )


@require_POST
@login_required
def logout_view(request):
    """End the current user session and redirect to the login page."""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def dashboard_redirect_view(request):
    """Route logged-in users to the dashboard matching their role."""
    if request.user.can_manage_trails():
        return redirect('accounts:admin_dashboard')
    return redirect('accounts:rider_dashboard')


@role_required(User.ROLE_RIDER)
def rider_dashboard_view(request):
    """Dashboard for Riders: their recent reviews and hazard reports."""
    return render(request, 'accounts/rider_dashboard.html', {
        'reviews': TrailReview.objects.filter(user=request.user).select_related('trail')[:5],
        'hazards': HazardReport.objects.filter(reported_by=request.user).select_related('trail', 'reported_by')[:5],
    })


@role_required(User.ROLE_STEWARD, User.ROLE_ADMIN)
def admin_dashboard_view(request):
    """Dashboard for Stewards and Administrators: trail management and hazard queue."""
    pending = HazardReport.objects.filter(status=HazardReport.Status.PENDING)
    return render(request, 'accounts/admin_dashboard.html', {
        'pending': pending.select_related('trail', 'reported_by'),
    })


@login_required
def profile_view(request):
    """Display the currently logged-in user's own profile."""
    return render(request, 'accounts/profile.html', {'profile_user': request.user})


@login_required
def profile_edit_view(request):
    """Allow the currently logged-in user to update their own profile details."""
    old_name = request.user.profile_photo.name if request.user.profile_photo else None
    storage = request.user.profile_photo.storage if request.user.profile_photo else None
    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user,
        )
        if form.is_valid():
            user = form.save()
            new_name = user.profile_photo.name if user.profile_photo else None
            if old_name and old_name != new_name and storage:
                storage.delete(old_name)
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})
