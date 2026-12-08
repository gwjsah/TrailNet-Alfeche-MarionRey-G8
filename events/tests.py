from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from trails.models import Trail

from .models import ChatMessage, EventRSVP, RideEvent

User = get_user_model()


class RideEventTests(TestCase):
    def setUp(self):
        self.rider = User.objects.create_user(
            username='rider1', email='rider1@example.com', password='Password1!'
        )
        self.other = User.objects.create_user(
            username='rider2', email='rider2@example.com', password='Password1!'
        )
        self.steward = User.objects.create_user(
            username='steward1', email='steward1@example.com', password='Password1!', role=User.ROLE_STEWARD
        )
        self.trail = Trail.objects.create(
            name='Magdooc Downhill',
            location_name='Talisay City',
            difficulty_level=Trail.Difficulty.BLACK,
            length_km='6.50',
            elev_gain_m=320,
            transport_guide='Habal-habal from Tabunok.',
        )

    def _future_str(self, hours=4):
        dt = timezone.localtime(timezone.now() + timedelta(hours=hours))
        return dt.strftime('%Y-%m-%dT%H:%M')

    def test_br08_rejects_event_less_than_2_hours_away(self):
        self.client.force_login(self.rider)
        res = self.client.post(reverse('events:create'), {
            'trail': self.trail.pk,
            'title': 'Too Soon Ride',
            'meeting_datetime': self._future_str(hours=1),
            'meeting_point': 'Tabunok Market',
            'pace_level': RideEvent.PaceLevel.CHILLED,
            'max_riders': 10,
        })
        self.assertEqual(res.status_code, 200)
        self.assertFalse(RideEvent.objects.filter(title='Too Soon Ride').exists())

    def test_br09_creator_auto_enrolled_as_going(self):
        self.client.force_login(self.rider)
        res = self.client.post(reverse('events:create'), {
            'trail': self.trail.pk,
            'title': 'Sunday Dawn Patrol',
            'meeting_datetime': self._future_str(hours=5),
            'meeting_point': 'Shell SRP',
            'pace_level': RideEvent.PaceLevel.MODERATE,
            'max_riders': 15,
        })
        self.assertEqual(res.status_code, 302)
        event = RideEvent.objects.get(title='Sunday Dawn Patrol')
        rsvp = EventRSVP.objects.get(event=event, user=self.rider)
        self.assertEqual(rsvp.status, EventRSVP.Status.GOING)

    def test_br10_chat_restricted_to_going_or_maybe(self):
        event = RideEvent.objects.create(
            trail=self.trail,
            creator=self.rider,
            title='Crew Ride',
            meeting_datetime=timezone.now() + timedelta(hours=5),
            meeting_point='Shell SRP',
        )
        EventRSVP.objects.create(event=event, user=self.rider, status=EventRSVP.Status.GOING)
        ChatMessage.objects.create(event=event, sender=self.rider, message_text='Bring extra tubes!')

        # Non-RSVP rider cannot view messages or post
        self.client.force_login(self.other)
        detail_res = self.client.get(reverse('events:detail', args=[event.pk]))
        self.assertNotContains(detail_res, 'Bring extra tubes!')
        self.assertEqual(self.client.get(reverse('events:chat_messages', args=[event.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(reverse('events:chat_post', args=[event.pk]), {'message_text': 'Hi'}).status_code,
            403,
        )

        # Declined rider also cannot access chat
        self.client.post(reverse('events:rsvp', args=[event.pk]), {'status': EventRSVP.Status.DECLINED})
        self.assertEqual(self.client.get(reverse('events:chat_messages', args=[event.pk])).status_code, 403)

        # Maybe rider CAN view and post
        self.client.post(reverse('events:rsvp', args=[event.pk]), {'status': EventRSVP.Status.MAYBE})
        self.assertEqual(self.client.get(reverse('events:chat_messages', args=[event.pk])).status_code, 200)
        post_res = self.client.post(
            reverse('events:chat_post', args=[event.pk]),
            {'message_text': 'On my way!'},
        )
        self.assertEqual(post_res.status_code, 302)
        self.assertTrue(ChatMessage.objects.filter(event=event, sender=self.other, message_text='On my way!').exists())

    def test_max_riders_capacity_enforced_for_going(self):
        event = RideEvent.objects.create(
            trail=self.trail,
            creator=self.rider,
            title='Small Crew',
            meeting_datetime=timezone.now() + timedelta(hours=5),
            meeting_point='Trailhead',
            max_riders=2,
        )
        EventRSVP.objects.create(event=event, user=self.rider, status=EventRSVP.Status.GOING)
        EventRSVP.objects.create(event=event, user=self.steward, status=EventRSVP.Status.GOING)

        self.client.force_login(self.other)
        self.client.post(reverse('events:rsvp', args=[event.pk]), {'status': EventRSVP.Status.GOING})
        self.assertFalse(EventRSVP.objects.filter(event=event, user=self.other).exists())

    def test_only_creator_or_steward_can_edit_or_delete_event(self):
        event = RideEvent.objects.create(
            trail=self.trail,
            creator=self.rider,
            title='Creator Ride',
            meeting_datetime=timezone.now() + timedelta(hours=5),
            meeting_point='Trailhead',
        )
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('events:update', args=[event.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('events:delete', args=[event.pk])).status_code, 403)

        self.client.force_login(self.steward)
        self.assertEqual(self.client.get(reverse('events:update', args=[event.pk])).status_code, 200)

    def test_rsvp_maybe_blocked_when_event_full(self):
        event = RideEvent.objects.create(
            trail=self.trail,
            creator=self.rider,
            title='Full Crew',
            meeting_datetime=timezone.now() + timedelta(hours=5),
            meeting_point='Trailhead',
            max_riders=2,
        )
        EventRSVP.objects.create(event=event, user=self.rider, status=EventRSVP.Status.GOING)
        EventRSVP.objects.create(event=event, user=self.steward, status=EventRSVP.Status.GOING)

        self.client.force_login(self.other)
        self.client.post(reverse('events:rsvp', args=[event.pk]), {'status': EventRSVP.Status.MAYBE})
        self.assertFalse(EventRSVP.objects.filter(event=event, user=self.other).exists())
        self.assertEqual(self.client.get(reverse('events:chat_messages', args=[event.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(reverse('events:chat_post', args=[event.pk]), {'message_text': 'Bypass'}).status_code,
            403,
        )

    def test_rsvp_and_chat_post_blocked_for_past_event(self):
        past_event = RideEvent.objects.create(
            trail=self.trail,
            creator=self.rider,
            title='Past Ride',
            meeting_datetime=timezone.now() - timedelta(hours=5),
            meeting_point='Trailhead',
            max_riders=10,
        )
        EventRSVP.objects.create(event=past_event, user=self.rider, status=EventRSVP.Status.GOING)

        self.client.force_login(self.other)
        self.client.post(reverse('events:rsvp', args=[past_event.pk]), {'status': EventRSVP.Status.GOING})
        self.assertFalse(EventRSVP.objects.filter(event=past_event, user=self.other).exists())

        self.client.force_login(self.rider)
        self.assertEqual(
            self.client.post(reverse('events:chat_post', args=[past_event.pk]), {'message_text': 'Late'}).status_code,
            403,
        )
