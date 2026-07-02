from django.test import TestCase

from apps.core.forms import NewsletterForm
from apps.core.models import NewsletterSubscriber


class NewsletterFormTests(TestCase):
    def test_valid_form(self):
        form = NewsletterForm(data={'email': 'sub@example.com'})
        self.assertTrue(form.is_valid())

    def test_blank_email_invalid(self):
        form = NewsletterForm(data={'email': ''})
        self.assertFalse(form.is_valid())

    def test_invalid_email(self):
        form = NewsletterForm(data={'email': 'not-an-email'})
        self.assertFalse(form.is_valid())

    def test_duplicate_active_email_raises_error(self):
        NewsletterSubscriber.objects.create(email='dup@example.com', is_active=True)
        form = NewsletterForm(data={'email': 'dup@example.com'})
        self.assertFalse(form.is_valid())
        self.assertIn('already subscribed', form.errors['email'][0].lower())

    def test_duplicate_inactive_email_allowed(self):
        NewsletterSubscriber.objects.create(email='dup@example.com', is_active=False)
        form = NewsletterForm(data={'email': 'dup@example.com'})
        self.assertTrue(form.is_valid())
