from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from trails.models import Trail

from .forms import ChatMessageForm, RideEventForm
from .models import ChatMessage, EventRSVP, RideEvent


def _can_manage_event(user, event):
    return event.creator_id == user.id or user.can_manage_trails()


def _user_can_chat(event, user):
    return EventRSVP.objects.filter(
        event=event,
        user=user,
        status__in=(EventRSVP.Status.GOING, EventRSVP.Status.MAYBE),
    ).exists()


@login_required
def event_list(request):
    """List scheduled ride events with trail/pace/timeframe filters."""
    trail_id = request.GET.get('trail', '').strip()
    pace = request.GET.get('pace', '').strip()
    when = request.GET.get('when', 'upcoming').strip()

    events = (
        RideEvent.objects.select_related('trail', 'creator')
        .annotate(
            going_count=Count('rsvps', filter=Q(rsvps__status=EventRSVP.Status.GOING), distinct=True),
            maybe_count=Count('rsvps', filter=Q(rsvps__status=EventRSVP.Status.MAYBE), distinct=True),
        )
    )
    now = timezone.now()
    if when == 'past':
        events = events.filter(meeting_datetime__lt=now).order_by('-meeting_datetime')
    elif when == 'all':
        events = events.order_by('meeting_datetime')
    else:
        when = 'upcoming'
        events = events.filter(meeting_datetime__gte=now).order_by('meeting_datetime')

    if trail_id.isdigit():
        events = events.filter(trail_id=int(trail_id))
    if pace in RideEvent.PaceLevel.values:
        events = events.filter(pace_level=pace)

    event_list_qs = list(events)
    user_rsvps = dict(
        EventRSVP.objects.filter(user=request.user, event__in=event_list_qs)
        .values_list('event_id', 'status')
    )
    for ev in event_list_qs:
        ev.my_rsvp = user_rsvps.get(ev.id)

    return render(request, 'events/event_list.html', {
        'events': event_list_qs,
        'trails': Trail.objects.all(),
        'pace_choices': RideEvent.PaceLevel.choices,
        'selected_trail': trail_id,
        'selected_pace': pace,
        'selected_when': when,
    })


@login_required
def event_detail(request, pk):
    """Show ride event details, attendee RSVPs, and crew chat (BR-10 gated)."""
    event = get_object_or_404(RideEvent.objects.select_related('trail', 'creator'), pk=pk)
    rsvps = list(event.rsvps.select_related('user'))

    going_rsvps = [r for r in rsvps if r.status == EventRSVP.Status.GOING]
    maybe_rsvps = [r for r in rsvps if r.status == EventRSVP.Status.MAYBE]
    declined_rsvps = [r for r in rsvps if r.status == EventRSVP.Status.DECLINED]

    my_rsvp = next((r for r in rsvps if r.user_id == request.user.id), None)
    can_chat = bool(my_rsvp and my_rsvp.can_access_chat)

    chat_messages = list(event.chat_messages.select_related('sender')) if can_chat else []
    chat_form = ChatMessageForm() if can_chat else None

    return render(request, 'events/event_detail.html', {
        'event': event,
        'going_rsvps': going_rsvps,
        'maybe_rsvps': maybe_rsvps,
        'declined_rsvps': declined_rsvps,
        'my_rsvp': my_rsvp,
        'can_chat': can_chat,
        'chat_messages': chat_messages,
        'chat_form': chat_form,
        'can_manage_event': _can_manage_event(request.user, event),
        'rsvp_statuses': EventRSVP.Status.choices,
    })


@login_required
def event_create(request):
    """Create a RideEvent (BR-08) and auto-RSVP creator as Going (BR-09)."""
    initial = {}
    trail_param = request.GET.get('trail', '').strip()
    if trail_param.isdigit():
        initial['trail'] = int(trail_param)

    form = RideEventForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            event = form.save(commit=False)
            event.creator = request.user
            event.save()
            EventRSVP.objects.create(
                event=event,
                user=request.user,
                status=EventRSVP.Status.GOING,
            )
        messages.success(request, f'Ride "{event.title}" scheduled! You are marked as Going.')
        return redirect(event)
    return render(request, 'events/event_form.html', {'form': form, 'is_edit': False})


@login_required
def event_update(request, pk):
    """Edit a RideEvent (creator or Steward/Admin only)."""
    event = get_object_or_404(RideEvent, pk=pk)
    if not _can_manage_event(request.user, event):
        raise PermissionDenied
    form = RideEventForm(request.POST or None, instance=event)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Ride "{event.title}" updated.')
        return redirect(event)
    return render(request, 'events/event_form.html', {'form': form, 'event': event, 'is_edit': True})


@login_required
def event_delete(request, pk):
    """Cancel/delete a RideEvent (creator or Steward/Admin only)."""
    event = get_object_or_404(RideEvent, pk=pk)
    if not _can_manage_event(request.user, event):
        raise PermissionDenied
    if request.method == 'POST':
        title = event.title
        event.delete()
        messages.success(request, f'Ride "{title}" cancelled.')
        return redirect('events:list')
    return render(request, 'events/event_confirm_delete.html', {'event': event})


@login_required
@require_POST
def event_rsvp(request, pk):
    """Set or update the current user's RSVP for a RideEvent."""
    status = request.POST.get('status', '').strip()
    if status not in EventRSVP.Status.values:
        messages.error(request, 'Invalid RSVP status.')
        return redirect('events:detail', pk=pk)

    with transaction.atomic():
        event = get_object_or_404(RideEvent.objects.select_for_update(), pk=pk)
        if not event.is_upcoming:
            messages.error(request, 'RSVPs are closed for past rides.')
            return redirect(event)
        existing = EventRSVP.objects.filter(event=event, user=request.user).first()
        needs_capacity = (
            (status == EventRSVP.Status.GOING and (not existing or existing.status != EventRSVP.Status.GOING))
            or (status == EventRSVP.Status.MAYBE and (not existing or existing.status == EventRSVP.Status.DECLINED))
        )
        if needs_capacity:
            going_count = event.rsvps.filter(status=EventRSVP.Status.GOING).count()
            if going_count >= event.max_riders:
                messages.error(request, f'This ride is full ({event.max_riders}/{event.max_riders} Going).')
                return redirect(event)

        EventRSVP.objects.update_or_create(
            event=event,
            user=request.user,
            defaults={'status': status},
        )

    messages.success(request, f'RSVP updated to {status}.')
    return redirect(event)


@login_required
@require_POST
def event_chat_post(request, pk):
    """Post a message to the event crew chat (BR-10: Going/Maybe only)."""
    event = get_object_or_404(RideEvent, pk=pk)
    wants_json = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if not event.is_upcoming or not _user_can_chat(event, request.user):
        if wants_json:
            return JsonResponse({'error': 'Crew chat is closed or requires an active Going/Maybe RSVP.'}, status=403)
        raise PermissionDenied

    form = ChatMessageForm(request.POST)
    if form.is_valid():
        msg = form.save(commit=False)
        msg.event = event
        msg.sender = request.user
        msg.save()
        if wants_json:
            return JsonResponse({
                'id': msg.id,
                'sender': msg.sender.full_name or msg.sender.username,
                'username': msg.sender.username,
                'message_text': msg.message_text,
                'sent_at': timezone.localtime(msg.sent_at).strftime('%b %d, %H:%M'),
            }, status=201)
        return redirect(f'{event.get_absolute_url()}#chat')

    if wants_json:
        return JsonResponse({'errors': form.errors}, status=400)
    messages.error(request, 'Message cannot be blank and must be 1000 characters or less.')
    return redirect(f'{event.get_absolute_url()}#chat')


@login_required
@require_GET
def event_chat_messages(request, pk):
    """Return crew chat messages as JSON for polling (BR-10: Going/Maybe only)."""
    event = get_object_or_404(RideEvent, pk=pk)
    if not _user_can_chat(event, request.user):
        return JsonResponse({'error': 'RSVP Going or Maybe to view crew chat.'}, status=403)

    qs = event.chat_messages.select_related('sender')
    after = request.GET.get('after', '').strip()
    if after.isdigit():
        qs = qs.filter(id__gt=int(after))
    qs = qs.order_by('id')[:100]

    data = [
        {
            'id': m.id,
            'sender': m.sender.full_name or m.sender.username,
            'username': m.sender.username,
            'message_text': m.message_text,
            'sent_at': timezone.localtime(m.sent_at).strftime('%b %d, %H:%M'),
        }
        for m in qs
    ]
    return JsonResponse({'messages': data})
