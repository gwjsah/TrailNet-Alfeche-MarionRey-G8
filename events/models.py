from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from trails.models import Trail


class RideEvent(models.Model):
    """Scheduled group mountain bike ride linked to a Trail (MOD-04)."""

    class PaceLevel(models.TextChoices):
        CHILLED = 'Chilled / Social'
        MODERATE = 'Moderate XC'
        HAMMER = 'Hammer / Race Pace'

    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='ride_events')
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_ride_events'
    )
    title = models.CharField(max_length=100)
    meeting_datetime = models.DateTimeField()
    meeting_point = models.CharField(max_length=150)
    pace_level = models.CharField(max_length=20, choices=PaceLevel, default=PaceLevel.CHILLED)
    max_riders = models.PositiveIntegerField(
        default=20,
        validators=[MinValueValidator(2), MaxValueValidator(100)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['meeting_datetime']

    @property
    def is_upcoming(self):
        return self.meeting_datetime >= timezone.now()

    @property
    def pace_css(self):
        return {
            self.PaceLevel.CHILLED: 'green',
            self.PaceLevel.MODERATE: 'blue',
            self.PaceLevel.HAMMER: 'black',
        }.get(self.pace_level, '')

    def get_absolute_url(self):
        return reverse('events:detail', args=[self.pk])

    def __str__(self):
        return f'{self.title} ({self.trail.name})'


class EventRSVP(models.Model):
    """Rider attendance commitment for a RideEvent (BR-09, BR-10)."""

    class Status(models.TextChoices):
        GOING = 'Going'
        MAYBE = 'Maybe'
        DECLINED = 'Declined'

    event = models.ForeignKey(RideEvent, on_delete=models.CASCADE, related_name='rsvps')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='event_rsvps')
    status = models.CharField(max_length=15, choices=Status)
    rsvp_time = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['status', '-rsvp_time']
        constraints = [
            models.UniqueConstraint(fields=['event', 'user'], name='unique_event_user_rsvp'),
        ]

    @property
    def can_access_chat(self):
        return self.status in (self.Status.GOING, self.Status.MAYBE)

    def __str__(self):
        return f'{self.user.username} -> {self.event.title}: {self.status}'


class ChatMessage(models.Model):
    """Crew chat message inside an active RideEvent room (BR-10)."""

    event = models.ForeignKey(RideEvent, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ride_chat_messages'
    )
    message_text = models.TextField(max_length=1000)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sent_at']

    def __str__(self):
        return f'{self.sender.username} in {self.event_id}: {self.message_text[:40]}'
