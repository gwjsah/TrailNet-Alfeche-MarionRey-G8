from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required

from .forms import TrailForm
from .models import Trail

User = get_user_model()
manager_required = role_required(User.ROLE_STEWARD, User.ROLE_ADMIN)


@login_required
def trail_list(request):
    q = request.GET.get('q', '').strip()
    difficulty = request.GET.get('difficulty', '')
    status = request.GET.get('status', '')

    trails = Trail.objects.all()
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


@login_required
def trail_detail(request, pk):
    return render(request, 'trails/trail_detail.html', {'trail': get_object_or_404(Trail, pk=pk)})


@manager_required
def trail_create(request):
    form = TrailForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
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
            form.save()
            messages.success(request, f'Trail "{trail.name}" was updated.')
            return redirect(trail)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'trails/trail_form.html', {'form': form, 'title': f'Edit {trail.name}', 'trail': trail})


@manager_required
def trail_delete(request, pk):
    trail = get_object_or_404(Trail, pk=pk)
    if request.method == 'POST':
        trail.delete()
        messages.success(request, f'Trail "{trail.name}" was deleted.')
        return redirect('trails:list')
    return render(request, 'trails/trail_confirm_delete.html', {'trail': trail})
