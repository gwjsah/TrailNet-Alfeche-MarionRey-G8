import io
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

User = get_user_model()


def _make_test_png():
    buf = io.BytesIO()
    Image.new('RGB', (2, 2), color=(16, 185, 129)).save(buf, format='PNG')
    return SimpleUploadedFile('avatar.png', buf.getvalue(), content_type='image/png')


class AccountHardeningTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.rider = User.objects.create_user('rider1', 'rider1@example.com', 'S3cure-pass-99')
        cls.superuser = User.objects.create_superuser('super1', 'super1@example.com', 'S3cure-pass-99')

    def test_registration_rejects_invalid_username_and_weak_password(self):
        resp = self.client.post(reverse('accounts:register'), {
            'username': 'bad user!',
            'full_name': '   ',
            'email': 'valid@example.com',
            'password1': 'weak',
            'password2': 'weak',
        })
        self.assertEqual(resp.status_code, 200)
        errors = resp.context['form'].errors
        self.assertIn('username', errors)
        self.assertIn('full_name', errors)
        self.assertIn('password1', errors)
        self.assertFalse(User.objects.filter(email='valid@example.com').exists())

    def test_registration_rejects_duplicate_email_case_insensitive(self):
        resp = self.client.post(reverse('accounts:register'), {
            'username': 'rider2',
            'full_name': 'Rider Two',
            'email': 'RIDER1@EXAMPLE.COM',
            'password1': 'S3cure-pass-99',
            'password2': 'S3cure-pass-99',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIn('email', resp.context['form'].errors)

    def test_profile_edit_updates_contact_bike_setup_and_photo(self):
        self.client.force_login(self.rider)
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                resp = self.client.post(reverse('accounts:profile_edit'), {
                    'full_name': 'Updated Rider',
                    'mtb_discipline': 'Trail',
                    'contact_number': '+63 917 555 0101',
                    'emergency_contact': 'Mom 0917 000 0000',
                    'bike_setup': '2024 Giant Trance X',
                    'profile_photo': _make_test_png(),
                })
                self.assertRedirects(resp, reverse('accounts:profile'))
                self.rider.refresh_from_db()
                self.assertEqual(self.rider.contact_number, '+63 917 555 0101')
                self.assertEqual(self.rider.bike_setup, '2024 Giant Trance X')
                self.assertTrue(bool(self.rider.profile_photo.name))

    def test_profile_edit_rejects_invalid_photo_and_contact(self):
        self.client.force_login(self.rider)
        bad_file = SimpleUploadedFile('notes.txt', b'not an image', content_type='text/plain')
        resp = self.client.post(reverse('accounts:profile_edit'), {
            'full_name': 'Updated Rider',
            'contact_number': 'abc',
            'profile_photo': bad_file,
        })
        self.assertEqual(resp.status_code, 200)
        errors = resp.context['form'].errors
        self.assertIn('contact_number', errors)
        self.assertIn('profile_photo', errors)

    def test_superuser_cannot_access_rider_only_dashboard(self):
        self.client.force_login(self.superuser)
        self.assertEqual(self.client.get(reverse('accounts:rider_dashboard')).status_code, 403)
        self.assertEqual(self.client.get(reverse('accounts:admin_dashboard')).status_code, 200)

    def test_logout_requires_post(self):
        self.client.force_login(self.rider)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)

    def test_profile_edit_deletes_replaced_photo(self):
        self.client.force_login(self.rider)
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                self.client.post(reverse('accounts:profile_edit'), {
                    'full_name': 'Rider One',
                    'profile_photo': _make_test_png(),
                })
                self.rider.refresh_from_db()
                first_name = self.rider.profile_photo.name
                storage = self.rider.profile_photo.storage
                self.assertTrue(storage.exists(first_name))

                self.client.post(reverse('accounts:profile_edit'), {
                    'full_name': 'Rider One',
                    'profile_photo': _make_test_png(),
                })
                self.rider.refresh_from_db()
                self.assertNotEqual(self.rider.profile_photo.name, first_name)
                self.assertFalse(storage.exists(first_name))

    def test_login_rate_limiting_returns_429(self):
        from django.core.cache import cache
        cache.clear()
        for _ in range(15):
            resp = self.client.post(reverse('accounts:login'), {
                'username': 'rider1',
                'password': 'WrongPassword1!',
            })
            self.assertEqual(resp.status_code, 200)
        resp = self.client.post(reverse('accounts:login'), {
            'username': 'rider1',
            'password': 'WrongPassword1!',
        })
        self.assertEqual(resp.status_code, 429)
        cache.clear()

    def test_login_next_blocks_http_downgrade_on_https(self):
        from django.core.cache import cache
        cache.clear()
        resp = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'rider1',
                'password': 'S3cure-pass-99',
                'next': 'http://testserver/accounts/profile/',
            },
            secure=True,
        )
        self.assertRedirects(resp, reverse('accounts:dashboard_redirect'), fetch_redirect_response=False)
