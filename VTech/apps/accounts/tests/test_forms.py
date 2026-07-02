from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.forms import (
    CustomUserCreationForm,
    CustomUserChangeForm,
    ProfileForm,
    LoginForm,
)
from apps.accounts.models import Profile

User = get_user_model()


class CustomUserCreationFormTests(TestCase):
    def test_valid_form(self):
        data = {
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        form = CustomUserCreationForm(data)
        self.assertTrue(form.is_valid())

    def test_form_sets_is_active_false(self):
        data = {
            'email': 'inactive@example.com',
            'full_name': 'Inactive User',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        form = CustomUserCreationForm(data)
        user = form.save()
        self.assertFalse(user.is_active)

    def test_password_mismatch(self):
        data = {
            'email': 'test@example.com',
            'full_name': 'Test',
            'password1': 'StrongPass123!',
            'password2': 'DifferentPass456!',
        }
        form = CustomUserCreationForm(data)
        self.assertFalse(form.is_valid())

    def test_blank_email(self):
        data = {
            'email': '',
            'full_name': 'Test',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        form = CustomUserCreationForm(data)
        self.assertFalse(form.is_valid())

    def test_save_creates_user(self):
        data = {
            'email': 'save@example.com',
            'full_name': 'Save Test',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        form = CustomUserCreationForm(data)
        self.assertTrue(form.is_valid())
        user = form.save()
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(user.email, 'save@example.com')


class CustomUserChangeFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='change@example.com', password='test')

    def test_form_valid(self):
        data = {'full_name': 'Updated Name', 'phone': '+1234567890', 'bio': 'New bio'}
        form = CustomUserChangeForm(data, instance=self.user)
        self.assertTrue(form.is_valid())

    def test_form_updates_user(self):
        data = {'full_name': 'Updated Name'}
        form = CustomUserChangeForm(data, instance=self.user)
        self.assertTrue(form.is_valid())
        form.save()
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Updated Name')

    def test_password_field_excluded(self):
        form = CustomUserChangeForm(instance=self.user)
        self.assertIsNone(form.fields.get('password'))


class ProfileFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='profileform@example.com', password='test')
        self.profile = Profile.objects.create(user=self.user)

    def test_valid_form(self):
        data = {
            'company': 'Test Corp',
            'designation': 'Developer',
            'city': 'New York',
            'country': 'USA',
        }
        form = ProfileForm(data, instance=self.profile)
        self.assertTrue(form.is_valid())

    def test_blank_fields_allowed(self):
        form = ProfileForm({}, instance=self.profile)
        self.assertTrue(form.is_valid())

    def test_save_updates_profile(self):
        data = {'company': 'Updated Corp', 'city': 'San Francisco'}
        form = ProfileForm(data, instance=self.profile)
        self.assertTrue(form.is_valid())
        form.save()
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.company, 'Updated Corp')
        self.assertEqual(self.profile.city, 'San Francisco')


class LoginFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='login@example.com', password='TestPass123!')
        self.user.is_active = True
        self.user.save()

    def test_form_fields_present(self):
        form = LoginForm()
        self.assertIn('username', form.fields)
        self.assertIn('password', form.fields)
        self.assertIn('remember_me', form.fields)

    def test_remember_me_default_true(self):
        form = LoginForm()
        self.assertTrue(form.fields['remember_me'].initial)
