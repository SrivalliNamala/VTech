from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Profile

User = get_user_model()


class RegisterViewTests(TestCase):
    def test_register_page_loads(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')

    def test_successful_registration(self):
        data = {
            'email': 'new@example.com',
            'full_name': 'New User',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        response = self.client.post(reverse('accounts:register'), data)
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertEqual(User.objects.count(), 1)
        user = User.objects.first()
        self.assertEqual(user.email, 'new@example.com')
        self.assertFalse(user.is_active)

    def test_authenticated_user_redirected(self):
        user = User.objects.create_user(email='auth@example.com', password='test')
        self.client.force_login(user)
        response = self.client.get(reverse('accounts:register'))
        self.assertRedirects(response, reverse('accounts:profile'))


class LoginViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='login@example.com', password='TestPass123!')

    def test_login_page_loads(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_successful_login(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'login@example.com',
            'password': 'TestPass123!',
            'remember_me': True,
        })
        self.assertRedirects(response, reverse('accounts:profile'))

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'login@example.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct email address and password.')


class LogoutViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='logout@example.com', password='test')

    def test_logout_redirects_home(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(response, reverse('core:home'))


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='profileview@example.com', password='TestPass123!',
            full_name='Profile User'
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertNotEqual(response.status_code, 200)

    def test_profile_page_loads(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/profile.html')
        self.assertContains(response, 'Profile User')

    def test_profile_update(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:profile'), {
            'full_name': 'Updated Name',
            'phone': '+1234567890',
            'bio': 'Updated bio',
            'company': 'Test Corp',
            'designation': 'Developer',
            'city': 'NYC',
            'country': 'USA',
            'website': '',
            'linkedin_url': '',
            'github_url': '',
            'twitter_url': '',
        })
        self.assertRedirects(response, reverse('accounts:profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Updated Name')
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.company, 'Test Corp')


class PasswordChangeViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='pwdchange@example.com', password='OldPass123!')

    def test_password_change(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:password_change'), {
            'old_password': 'OldPass123!',
            'new_password1': 'NewStrong456!',
            'new_password2': 'NewStrong456!',
        })
        self.assertRedirects(response, reverse('accounts:password_change_done'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrong456!'))


class PasswordResetViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='reset@example.com', password='TestPass123!',
            is_active=True
        )

    def test_password_reset_page_loads(self):
        response = self.client.get(reverse('accounts:password_reset'))
        self.assertEqual(response.status_code, 200)

    def test_password_reset_submit(self):
        response = self.client.post(reverse('accounts:password_reset'), {
            'email': 'reset@example.com',
        })
        self.assertRedirects(response, reverse('accounts:password_reset_done'))


class VerifyEmailTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='verify@example.com', password='test',
            is_active=False
        )

    def test_invalid_verification_link_redirects(self):
        response = self.client.get(reverse('accounts:verify_email', kwargs={
            'uidb64': 'invalid',
            'token': 'invalid-token',
        }))
        self.assertRedirects(response, reverse('accounts:register'))
