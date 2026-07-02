from django.test import TestCase
from django.test.client import RequestFactory

from apps.core.security.middleware import SecurityHeadersMiddleware, SessionSecurityMiddleware
from apps.core.security.validators import ComplexityValidator


class SecurityHeadersMiddlewareTests(TestCase):
    def setUp(self):
        self.middleware = SecurityHeadersMiddleware(lambda req: HttpResponseMock())
        self.factory = RequestFactory()

    def test_security_headers_set(self):
        request = self.factory.get('/')
        response = self.middleware(request)
        self.assertIn('Content-Security-Policy', response)
        self.assertIn('Referrer-Policy', response)
        self.assertIn('Permissions-Policy', response)
        self.assertIn('X-Content-Type-Options', response)
        self.assertIn('X-Frame-Options', response)
        self.assertEqual(response['X-Frame-Options'], 'DENY')
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')


class ComplexityValidatorTests(TestCase):
    def setUp(self):
        self.validator = ComplexityValidator()

    def test_valid_password(self):
        try:
            self.validator.validate('StrongP@ss1')
        except Exception as e:
            self.fail(f'Valid password raised error: {e}')

    def test_too_short(self):
        with self.assertRaises(Exception):
            self.validator.validate('Sh@1')

    def test_no_uppercase(self):
        with self.assertRaises(Exception):
            self.validator.validate('weakpass1@')

    def test_no_digit(self):
        with self.assertRaises(Exception):
            self.validator.validate('WeakPass@')

    def test_no_special(self):
        with self.assertRaises(Exception):
            self.validator.validate('WeakPass1')


class HttpResponseMock:
    def __init__(self):
        self.headers = {}

    def __setitem__(self, key, value):
        self.headers[key] = value

    def __getitem__(self, key):
        return self.headers[key]

    def __contains__(self, key):
        return key in self.headers

    def get(self, key, default=None):
        return self.headers.get(key, default)
