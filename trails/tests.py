from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Trail

User = get_user_model()
TRAIL = dict(
    name='Test Trail', location_name='Cebu', difficulty_level='Blue',
    length_km='5.00', elev_gain_m=100, status='Open', transport_guide='Take a habal-habal.',
)


class TrailTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.rider = User.objects.create_user('rider', 'r@x.com', 'pw')
        cls.steward = User.objects.create_user('steward', 'st@x.com', 'pw', role=User.ROLE_STEWARD)
        cls.trail = Trail.objects.create(**{**TRAIL, 'name': 'Existing'})

    def test_anonymous_redirected_to_login(self):
        self.assertEqual(self.client.get(reverse('trails:list')).status_code, 302)

    def test_rider_can_browse_but_not_manage(self):
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(reverse('trails:list')).status_code, 200)
        self.assertEqual(self.client.get(self.trail.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get(reverse('trails:create')).status_code, 403)
        self.assertEqual(self.client.post(reverse('trails:create'), TRAIL).status_code, 403)
        self.assertEqual(self.client.post(reverse('trails:delete', args=[self.trail.pk])).status_code, 403)
        self.assertTrue(Trail.objects.filter(pk=self.trail.pk).exists())

    def test_steward_crud(self):
        self.client.force_login(self.steward)
        self.client.post(reverse('trails:create'), TRAIL)
        trail = Trail.objects.get(name='Test Trail')
        self.assertEqual(trail.created_by, self.steward)
        self.client.post(reverse('trails:update', args=[trail.pk]), {**TRAIL, 'status': 'Maintenance'})
        trail.refresh_from_db()
        self.assertEqual(trail.status, 'Maintenance')
        self.client.post(reverse('trails:delete', args=[trail.pk]))
        self.assertFalse(Trail.objects.filter(pk=trail.pk).exists())

    def test_validation(self):
        self.client.force_login(self.steward)
        for bad in ({'length_km': '0'}, {'length_km': '-1'}, {'name': 'Existing'}):
            resp = self.client.post(reverse('trails:create'), {**TRAIL, **bad})
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.context['form'].errors)

    def test_search_and_filters(self):
        Trail.objects.create(**{**TRAIL, 'name': 'Magdooc', 'location_name': 'Talisay', 'difficulty_level': 'Green', 'status': 'Maintenance'})
        self.client.force_login(self.rider)
        url = reverse('trails:list')
        names = lambda **q: {t.name for t in self.client.get(url, q).context['trails']}
        self.assertEqual(names(q='talisay'), {'Magdooc'})
        self.assertEqual(names(difficulty='Green'), {'Magdooc'})
        self.assertEqual(names(status='Open'), {'Existing'})

    def test_dashboards_by_role(self):
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(reverse('accounts:rider_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('accounts:admin_dashboard')).status_code, 403)
        self.client.force_login(self.steward)
        self.assertRedirects(self.client.get(reverse('accounts:dashboard_redirect')), reverse('accounts:admin_dashboard'))
        self.assertContains(self.client.get(reverse('accounts:admin_dashboard')), 'Add New Trail')

    def test_register_defaults_to_rider_and_profile_edit(self):
        self.client.post(reverse('accounts:register'), {
            'username': 'new', 'full_name': 'New Rider', 'email': 'n@x.com',
            'password1': 'S3cure-pass-99', 'password2': 'S3cure-pass-99',
        })
        user = User.objects.get(username='new')
        self.assertEqual(user.role, 'Rider')
        self.client.force_login(user)
        self.client.post(reverse('accounts:profile_edit'), {
            'full_name': 'N R', 'mtb_discipline': 'Enduro', 'emergency_contact': 'Mom 0917',
        })
        user.refresh_from_db()
        self.assertEqual((user.full_name, user.mtb_discipline), ('N R', 'Enduro'))
