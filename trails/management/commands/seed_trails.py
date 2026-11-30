from django.core.management.base import BaseCommand

from trails.models import Trail

PILOT_TRAILS = [
    {
        'name': 'Magdooc',
        'location_name': 'Talisay City, Cebu',
        'difficulty_level': Trail.Difficulty.BLUE,
        'length_km': '8.50',
        'elev_gain_m': 420,
        'transport_guide': (
            'From Cebu City, take a jeepney or V-hire to Talisay City proper (about 45 min). '
            'From Talisay, hire a habal-habal to the Magdooc trailhead (about 20 min, PHP 100-150 one way). '
            'Agree on a pickup time with your driver before you start riding.'
        ),
    },
    {
        'name': 'Ichipan',
        'location_name': 'Minglanilla, Cebu',
        'difficulty_level': Trail.Difficulty.BLACK,
        'length_km': '6.20',
        'elev_gain_m': 510,
        'transport_guide': (
            'Take a jeepney or bus to Minglanilla town proper (about 1 hr from Cebu City). '
            'Hire a habal-habal up to the Ichipan staging area (about 25 min, PHP 150-200 one way). '
            'Shuttle bikes only fit on larger vehicles, so book a pickup truck ahead of time for groups.'
        ),
    },
    {
        'name': 'Tayad-Tayad',
        'location_name': 'Busay, Cebu City',
        'difficulty_level': Trail.Difficulty.DOUBLE_BLACK,
        'length_km': '4.80',
        'elev_gain_m': 380,
        'transport_guide': (
            'From Cebu City, take a habal-habal or taxi up the Busay road to the Tayad-Tayad entry point '
            '(about 30 min, PHP 150-250). A habal-habal can carry one rider and one bike at a time; '
            'groups should arrange a shuttle. Expect no mobile signal on the lower sections.'
        ),
    },
]


class Command(BaseCommand):
    help = 'Seed the 3 Cebu pilot trails (safe to run repeatedly).'

    def handle(self, *args, **options):
        for data in PILOT_TRAILS:
            _, created = Trail.objects.get_or_create(name=data['name'], defaults=data)
            self.stdout.write(f'{"Created" if created else "Exists "}: {data["name"]}')
