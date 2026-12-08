from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import HazardReport, Trail, TrailReview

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

    def test_public_landing_and_trails_while_writes_require_login(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)
        self.assertEqual(self.client.get(reverse('trails:list')).status_code, 200)
        self.assertEqual(self.client.get(self.trail.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get(reverse('trails:create')).status_code, 302)
        self.assertEqual(self.client.get(reverse('trails:review_create', args=[self.trail.pk])).status_code, 302)

    def test_authenticated_home_redirects_to_dashboard(self):
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(reverse('home')).status_code, 302)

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
        self.assertContains(self.client.get(reverse('accounts:admin_dashboard')), 'Add trail')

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


class ReviewHazardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.rider = User.objects.create_user('rider', 'r@x.com', 'pw')
        cls.other = User.objects.create_user('other', 'o@x.com', 'pw')
        cls.steward = User.objects.create_user('steward', 'st@x.com', 'pw', role=User.ROLE_STEWARD)
        cls.trail = Trail.objects.create(**TRAIL)

    def review(self, user, rating=4):
        return TrailReview.objects.create(trail=self.trail, user=user, rating=rating)

    def hazard(self, user, status='Pending'):
        return HazardReport.objects.create(
            trail=self.trail, reported_by=user, hazard_type='Fallen Tree', description='Blocked', status=status)

    def test_review_create_validation_and_one_per_user(self):
        self.client.force_login(self.rider)
        url = reverse('trails:review_create', args=[self.trail.pk])
        for bad in (0, 6):
            self.assertEqual(self.client.post(url, {'rating': bad}).status_code, 200)
        self.assertEqual(TrailReview.objects.count(), 0)
        self.client.post(url, {'rating': 5, 'review_text': 'Great'})
        self.assertEqual(TrailReview.objects.count(), 1)
        resp = self.client.get(url)  # BR-11: second attempt goes to edit
        self.assertRedirects(resp, reverse('trails:review_update', args=[TrailReview.objects.get().pk]))
        self.client.post(url, {'rating': 1})
        self.assertEqual(TrailReview.objects.count(), 1)

    def test_review_ownership_and_moderation(self):
        review = self.review(self.rider)
        edit, delete = (reverse(f'trails:review_{a}', args=[review.pk]) for a in ('update', 'delete'))
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(edit, {'rating': 1}).status_code, 403)
        self.assertEqual(self.client.post(delete).status_code, 403)
        self.client.force_login(self.steward)
        self.assertEqual(self.client.post(edit, {'rating': 1}).status_code, 403)  # moderators delete only
        self.client.post(delete)
        self.assertEqual(TrailReview.objects.count(), 0)

    def test_detail_shows_average_rating(self):
        self.review(self.rider, 5)
        self.review(self.other, 2)
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(self.trail.get_absolute_url()).context['avg_rating'], 3.5)

    def test_hazard_rider_lifecycle(self):
        self.client.force_login(self.rider)
        self.client.post(reverse('trails:hazard_create', args=[self.trail.pk]), {'hazard_type': 'Fee Change', 'description': 'PHP 50 now'})
        report = HazardReport.objects.get()
        self.assertEqual((report.status, report.reported_by), ('Pending', self.rider))
        self.client.post(reverse('trails:hazard_update', args=[report.pk]), {'hazard_type': 'Fee Change', 'description': 'PHP 80'})
        report.refresh_from_db()
        self.assertEqual(report.description, 'PHP 80')
        self.client.post(reverse('trails:hazard_delete', args=[report.pk]))
        self.assertEqual(HazardReport.objects.count(), 0)

    def test_hazard_locked_after_review_and_not_editable_by_others(self):
        report = self.hazard(self.rider, status='Verified')
        self.client.force_login(self.rider)
        self.client.post(reverse('trails:hazard_update', args=[report.pk]), {'hazard_type': 'Fee Change', 'description': 'x'})
        self.client.post(reverse('trails:hazard_delete', args=[report.pk]))
        report.refresh_from_db()
        self.assertEqual(report.description, 'Blocked')
        pending = self.hazard(self.rider)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(reverse('trails:hazard_delete', args=[pending.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('trails:hazard_update', args=[pending.pk])).status_code, 403)

    def test_status_changes_are_steward_only(self):
        report = self.hazard(self.rider)
        url = reverse('trails:hazard_status', args=[report.pk])
        self.client.force_login(self.rider)
        self.assertEqual(self.client.post(url, {'status': 'Verified'}).status_code, 403)
        self.client.force_login(self.steward)
        self.client.post(url, {'status': 'Verified'})
        report.refresh_from_db()
        self.assertEqual(report.status, 'Verified')
        self.client.post(url, {'status': 'Bogus'})
        report.refresh_from_db()
        self.assertEqual(report.status, 'Verified')
        self.client.post(reverse('trails:hazard_delete', args=[report.pk]))  # steward may delete any
        self.assertEqual(HazardReport.objects.count(), 0)

    def test_dashboards_show_live_data(self):
        self.review(self.rider)
        self.hazard(self.rider)
        self.client.force_login(self.rider)
        resp = self.client.get(reverse('accounts:rider_dashboard'))
        self.assertEqual((len(resp.context['reviews']), len(resp.context['hazards'])), (1, 1))
        self.client.force_login(self.steward)
        resp = self.client.get(reverse('accounts:admin_dashboard'))
        self.assertEqual(len(resp.context['pending']), 1)
        self.assertContains(resp, 'Dismiss')


class UiRenderTests(TestCase):
    """Smoke tests for the redesigned templates: every page renders, and the dashboard board/feed obey the rules."""

    @classmethod
    def setUpTestData(cls):
        cls.rider = User.objects.create_user('rider', 'r@x.com', 'pw')
        cls.other = User.objects.create_user('other', 'o@x.com', 'pw')
        cls.admin = User.objects.create_user('boss', 'b@x.com', 'pw', role=User.ROLE_ADMIN)
        cls.open_trail = Trail.objects.create(**TRAIL)
        cls.problem = Trail.objects.create(**{**TRAIL, 'name': 'Ichipan', 'status': 'Maintenance'})
        cls.review = TrailReview.objects.create(trail=cls.open_trail, user=cls.rider, rating=4, review_text='Fast')
        cls.hazard = HazardReport.objects.create(
            trail=cls.open_trail, reported_by=cls.rider, hazard_type='Fallen Tree', description='Log across')
        HazardReport.objects.create(
            trail=cls.open_trail, reported_by=cls.other, hazard_type='Fee Change', description='Gone', status='Dismissed')

    def test_every_page_renders(self):
        pages = [
            reverse('accounts:login'), reverse('accounts:register'),
            reverse('accounts:rider_dashboard'), reverse('accounts:admin_dashboard'),
            reverse('accounts:profile'), reverse('accounts:profile_edit'),
            reverse('trails:list'), reverse('trails:create'),
            self.open_trail.get_absolute_url(),
            reverse('trails:update', args=[self.open_trail.pk]),
            reverse('trails:delete', args=[self.open_trail.pk]),
            reverse('trails:review_create', args=[self.problem.pk]),
            reverse('trails:review_update', args=[self.review.pk]),
            reverse('trails:hazard_create', args=[self.open_trail.pk]),
            reverse('trails:hazard_update', args=[self.hazard.pk]),
        ]
        self.client.force_login(self.admin)  # admin can open admin pages; rider-only pages checked below
        for url in pages:
            if url in (reverse('accounts:login'), reverse('accounts:register')):
                continue
            with self.subTest(url=url, role='admin'):
                self.assertIn(self.client.get(url).status_code, (200, 302, 403))
        self.client.force_login(self.rider)
        for url in pages[2:]:
            with self.subTest(url=url, role='rider'):
                self.assertIn(self.client.get(url).status_code, (200, 302, 403))
        self.client.logout()
        for url in pages[:2]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_dashboard_board_and_feed(self):
        self.client.force_login(self.rider)
        resp = self.client.get(reverse('accounts:rider_dashboard'))
        html = resp.content.decode()
        self.assertLess(html.index('Ichipan'), html.index('Test Trail'))  # problem trails first
        self.assertContains(resp, 'unverified')
        self.assertContains(resp, 'Fallen Tree')
        self.assertNotContains(resp, 'Fee Change')  # dismissed hazards never shown
        self.assertContains(resp, 'reviewed')

    def test_admin_strip_only_for_admins(self):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('accounts:admin_dashboard')), 'Pending hazards need review')
        self.client.force_login(self.rider)
        self.assertNotContains(self.client.get(reverse('accounts:rider_dashboard')), 'Pending hazards need review')


class HardeningTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.rider = User.objects.create_user('hrider', 'hr@x.com', 'S3cure-pass-99')
        cls.steward = User.objects.create_user('hsteward', 'hst@x.com', 'S3cure-pass-99', role=User.ROLE_STEWARD)
        cls.trail = Trail.objects.create(**{**TRAIL, 'name': 'Hardened Trail', 'created_by': cls.steward})
        cls.review = TrailReview.objects.create(trail=cls.trail, user=cls.rider, rating=4, review_text='Solid')
        cls.hazard = HazardReport.objects.create(
            trail=cls.trail, reported_by=cls.rider, hazard_type='Fallen Tree', description='Tree down'
        )

    def test_invalid_trail_id_returns_404(self):
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(reverse('trails:detail', args=[999999])).status_code, 404)
        self.client.force_login(self.steward)
        self.assertEqual(self.client.get(reverse('trails:update', args=[999999])).status_code, 404)

    @override_settings(DEBUG=False, ALLOWED_HOSTS=['testserver'])
    def test_custom_404_page_when_debug_false(self):
        self.client.force_login(self.rider)
        resp = self.client.get('/trails/999999/')
        self.assertEqual(resp.status_code, 404)
        self.assertContains(resp, '404 — Trail not found', status_code=404)

    def test_trail_form_rejects_whitespace_only_and_out_of_range(self):
        self.client.force_login(self.steward)
        resp = self.client.post(reverse('trails:create'), {
            **TRAIL,
            'name': '   ',
            'location_name': '   ',
            'transport_guide': '   ',
            'length_km': '999.00',
            'elev_gain_m': 20000,
        })
        self.assertEqual(resp.status_code, 200)
        errors = resp.context['form'].errors
        for field in ('name', 'location_name', 'transport_guide', 'length_km', 'elev_gain_m'):
            self.assertIn(field, errors)

    def test_hazard_form_rejects_whitespace_only_description(self):
        self.client.force_login(self.rider)
        resp = self.client.post(reverse('trails:hazard_create', args=[self.trail.pk]), {
            'hazard_type': 'Fallen Tree',
            'description': '     ',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIn('description', resp.context['form'].errors)

    def test_delete_and_status_actions_require_post(self):
        self.client.force_login(self.steward)
        self.assertEqual(self.client.get(reverse('trails:review_delete', args=[self.review.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse('trails:hazard_delete', args=[self.hazard.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse('trails:hazard_status', args=[self.hazard.pk])).status_code, 405)

    def test_trail_list_annotates_avg_rating(self):
        self.client.force_login(self.rider)
        resp = self.client.get(reverse('trails:list'))
        self.assertEqual(resp.status_code, 200)
        listed = resp.context['trails'][0]
        self.assertTrue(hasattr(listed, 'avg_rating'))
        self.assertEqual(listed.avg_rating, 4.0)

    @override_settings(DEBUG=False)
    def test_seed_demo_blocked_when_debug_false(self):
        from django.core.management import call_command
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command('seed_demo')

    def test_review_and_hazard_forms_enforce_max_length(self):
        self.client.force_login(self.rider)
        resp = self.client.post(reverse('trails:hazard_create', args=[self.trail.pk]), {
            'hazard_type': 'Fallen Tree',
            'description': 'x' * 1001,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIn('description', resp.context['form'].errors)

        resp = self.client.post(reverse('trails:review_update', args=[self.review.pk]), {
            'rating': 5,
            'review_text': 'x' * 2001,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIn('review_text', resp.context['form'].errors)
