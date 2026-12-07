from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import ChatMessage, EventRSVP, RideEvent
from trails.management.commands.seed_trails import PILOT_TRAILS
from trails.models import HazardReport, Trail, TrailReview

User = get_user_model()

DEMO_ACCOUNTS = [
    ('demo_rider', 'rider@trailnet.test', 'TrailRider1!', User.ROLE_RIDER, 'Marco Santos', 'Enduro'),
    ('demo_steward', 'steward@trailnet.test', 'TrailSteward1!', User.ROLE_STEWARD, 'Elena Reyes', 'Trail'),
    ('demo_admin', 'admin@trailnet.test', 'TrailAdmin1!', User.ROLE_ADMIN, 'Carlos Mendoza', 'Cross-Country'),
]


class Command(BaseCommand):
    help = 'Seed pilot trails, one test account per role, and sample reviews/hazards/rides.'

    def handle(self, *args, **options):
        for data in PILOT_TRAILS:
            Trail.objects.get_or_create(name=data['name'], defaults=data)

        users = {}
        for username, email, password, role, full_name, discipline in DEMO_ACCOUNTS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'role': role,
                    'full_name': full_name,
                    'mtb_discipline': discipline,
                    'is_staff': role == User.ROLE_ADMIN,
                    'is_superuser': role == User.ROLE_ADMIN,
                },
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(f'Created {role}: {username}')
            else:
                self.stdout.write(f'Exists  {role}: {username}')
            users[role] = user

        rider = users[User.ROLE_RIDER]
        steward = users[User.ROLE_STEWARD]
        magdooc = Trail.objects.filter(name='Magdooc').first()
        ichipan = Trail.objects.filter(name='Ichipan').first()

        if magdooc:
            TrailReview.objects.get_or_create(
                trail=magdooc,
                user=rider,
                defaults={
                    'rating': 5,
                    'review_text': 'Fast flowy berms after the ridge section. Habal-habal drivers were right at Tabunok.',
                },
            )
            HazardReport.objects.get_or_create(
                trail=magdooc,
                reported_by=rider,
                hazard_type=HazardReport.HazardType.TREE,
                defaults={
                    'description': 'Small fallen bamboo across the lower switchback; rideable on the left line.',
                    'status': HazardReport.Status.PENDING,
                },
            )
            event, ev_created = RideEvent.objects.get_or_create(
                trail=magdooc,
                title='Sunday Dawn Patrol @ Magdooc',
                defaults={
                    'creator': steward,
                    'meeting_datetime': timezone.now() + timedelta(days=3),
                    'meeting_point': 'Tabunok Public Market Staging',
                    'pace_level': RideEvent.PaceLevel.MODERATE,
                    'max_riders': 15,
                },
            )
            if ev_created:
                EventRSVP.objects.get_or_create(event=event, user=steward, defaults={'status': EventRSVP.Status.GOING})
                EventRSVP.objects.get_or_create(event=event, user=rider, defaults={'status': EventRSVP.Status.GOING})
                ChatMessage.objects.create(
                    event=event,
                    sender=steward,
                    message_text='Rollout is 6:00 AM sharp. Bring at least 1.5L of water and a spare tube.',
                )

        if ichipan:
            HazardReport.objects.get_or_create(
                trail=ichipan,
                reported_by=steward,
                hazard_type=HazardReport.HazardType.MUDSLIDE,
                defaults={
                    'description': 'Loose clay after yesterday rain on the steep chute. Use caution.',
                    'status': HazardReport.Status.VERIFIED,
                },
            )

        self.stdout.write(self.style.SUCCESS('Demo seed complete.'))
