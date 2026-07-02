from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.auth_backends import EmailOrUsernameBackend
from apps.accounts.utils import EmailVerificationTokenGenerator

User = get_user_model()


class EmailOrUsernameBackendTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='authbackend@example.com', password='TestPass123!'
        )
        self.backend = EmailOrUsernameBackend()

    def test_authenticate_with_email(self):
        result = self.backend.authenticate(
            request=None, username='authbackend@example.com', password='TestPass123!'
        )
        self.assertIsNotNone(result)
        self.assertEqual(result.email, 'authbackend@example.com')

    def test_authenticate_with_wrong_password(self):
        result = self.backend.authenticate(
            request=None, username='authbackend@example.com', password='wrongpassword'
        )
        self.assertIsNone(result)

    def test_authenticate_with_nonexistent_email(self):
        result = self.backend.authenticate(
            request=None, username='nobody@example.com', password='test'
        )
        self.assertIsNone(result)

    def test_authenticate_case_insensitive(self):
        result = self.backend.authenticate(
            request=None, username='AUTHBACKEND@EXAMPLE.COM', password='TestPass123!'
        )
        self.assertIsNotNone(result)

    def test_authenticate_with_none_email(self):
        result = self.backend.authenticate(request=None, username=None, password='test')
        self.assertIsNone(result)


class EmailVerificationTokenGeneratorTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='token@example.com', password='test'
        )
        self.generator = EmailVerificationTokenGenerator()

    def test_make_token_and_check_token(self):
        token = self.generator.make_token(self.user)
        self.assertTrue(self.generator.check_token(self.user, token))

    def test_check_token_with_invalid_token(self):
        self.assertFalse(self.generator.check_token(self.user, 'invalid-token'))

    def test_check_token_with_wrong_user(self):
        token = self.generator.make_token(self.user)
        other_user = User.objects.create_user(
            email='other@example.com', password='test'
        )
        self.assertFalse(self.generator.check_token(other_user, token))
