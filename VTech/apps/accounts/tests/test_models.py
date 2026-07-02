from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.models import Profile

User = get_user_model()


class CustomUserModelTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(email='test@example.com', password='TestPass123!')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('TestPass123!'))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_approved)

    def test_create_user_without_email_raises_error(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password='testpass123')

    def test_create_superuser(self):
        admin = User.objects.create_superuser(email='admin@example.com', password='AdminPass123!')
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_active)

    def test_create_superuser_with_invalid_staff(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(email='admin@test.com', password='test', is_staff=False)

    def test_user_str_returns_full_name_or_email(self):
        user = User.objects.create_user(email='test@example.com', password='test', full_name='Test User')
        self.assertEqual(str(user), 'Test User')
        user2 = User.objects.create_user(email='onlyemail@example.com', password='test')
        self.assertEqual(str(user2), 'onlyemail@example.com')

    def test_get_full_name(self):
        user = User.objects.create_user(email='test@example.com', password='test', full_name='John Doe')
        self.assertEqual(user.get_full_name(), 'John Doe')

    def test_get_short_name(self):
        user = User.objects.create_user(email='john@example.com', password='test')
        self.assertEqual(user.get_short_name(), 'john')

    def test_user_defaults(self):
        user = User.objects.create_user(email='defaults@example.com', password='test')
        self.assertEqual(user.full_name, '')
        self.assertEqual(user.phone, '')
        self.assertEqual(user.bio, '')
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_approved)
        self.assertFalse(user.is_staff)


class ProfileModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='profile@example.com', password='test')

    def test_profile_created_with_defaults(self):
        profile = Profile.objects.create(user=self.user)
        self.assertEqual(profile.company, '')
        self.assertEqual(profile.designation, '')
        self.assertEqual(profile.address, '')
        self.assertEqual(profile.city, '')
        self.assertEqual(profile.country, '')
        self.assertEqual(profile.website, '')
        self.assertEqual(profile.linkedin_url, '')
        self.assertEqual(profile.github_url, '')
        self.assertEqual(profile.twitter_url, '')

    def test_profile_str(self):
        profile = Profile.objects.create(user=self.user, company='Acme Inc')
        expected = f"{self.user.email} - Acme Inc"
        self.assertEqual(str(profile), expected)

    def test_profile_str_no_company(self):
        profile = Profile.objects.create(user=self.user)
        expected = f"{self.user.email} - No Company"
        self.assertEqual(str(profile), expected)

    def test_profile_one_to_one_relation(self):
        profile = Profile.objects.create(user=self.user)
        self.assertEqual(profile.user, self.user)
        self.assertEqual(self.user.profile, profile)
