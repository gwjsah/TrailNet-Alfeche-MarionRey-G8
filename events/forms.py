from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import ChatMessage, RideEvent


def _clean_required_text(value, label):
    text = (value or '').strip()
    if not text:
        raise forms.ValidationError(f'{label} cannot be blank or whitespace only.')
    return text


class RideEventForm(forms.ModelForm):
    """Form for creating and updating a RideEvent, enforcing BR-08."""

    meeting_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'],
        help_text='Must be scheduled at least 2 hours from now.',
    )

    class Meta:
        model = RideEvent
        fields = ('trail', 'title', 'meeting_datetime', 'meeting_point', 'pace_level', 'max_riders')

    def clean_title(self):
        return _clean_required_text(self.cleaned_data.get('title'), 'Event title')

    def clean_meeting_point(self):
        return _clean_required_text(self.cleaned_data.get('meeting_point'), 'Meeting point')

    def clean_meeting_datetime(self):
        dt = self.cleaned_data.get('meeting_datetime')
        if dt is not None:
            if timezone.is_naive(dt):
                dt = timezone.make_aware(dt, timezone.get_current_timezone())
            min_allowed = timezone.now() + timedelta(hours=2)
            if dt < min_allowed:
                raise forms.ValidationError(
                    'Meeting time must be scheduled at least 2 hours in advance.'
                )
        return dt


class ChatMessageForm(forms.ModelForm):
    """Form for posting a message in an event crew chat (max 1000 chars)."""

    class Meta:
        model = ChatMessage
        fields = ('message_text',)
        widgets = {
            'message_text': forms.Textarea(
                attrs={
                    'rows': 2,
                    'maxlength': 1000,
                    'placeholder': 'Coordinate meetup details, weather, or gear...',
                }
            ),
        }
        labels = {'message_text': ''}

    def clean_message_text(self):
        text = _clean_required_text(self.cleaned_data.get('message_text'), 'Message')
        if len(text) > 1000:
            raise forms.ValidationError('Message must be 1000 characters or less.')
        return text
