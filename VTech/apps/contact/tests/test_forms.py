from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.contact.forms import InquiryForm


@override_settings(DEBUG=True)
class InquiryFormTests(TestCase):
    def test_valid_form(self):
        data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'subject': 'general',
            'message': 'Hello!',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': '',
        }
        form = InquiryForm(data)
        self.assertTrue(form.is_valid())

    @override_settings(DEBUG=False)
    @patch('requests.post')
    def test_valid_form_with_recaptcha(self, mock_post):
        mock_post.return_value.json.return_value = {'success': True, 'score': 0.9}
        data = {
            'name': 'Jane Doe',
            'email': 'jane@example.com',
            'subject': 'general',
            'message': 'Hello via reCAPTCHA!',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': 'fake-token',
        }
        form = InquiryForm(data)
        self.assertTrue(form.is_valid())

    @override_settings(DEBUG=False)
    def test_recaptcha_failure(self):
        data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'subject': 'general',
            'message': 'Test',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': '',
        }
        form = InquiryForm(data)
        self.assertFalse(form.is_valid())
        self.assertIn('recaptcha_token', form.errors)

    def test_honeypot_detected(self):
        data = {
            'name': 'Spammer',
            'email': 'spam@example.com',
            'subject': 'general',
            'message': 'Spam!',
            'honeypot': 'I am a bot',
            'timestamp': '',
            'recaptcha_token': '',
        }
        form = InquiryForm(data)
        self.assertFalse(form.is_valid())
        self.assertIn('honeypot', form.errors)

    def test_subject_choices(self):
        data = {
            'name': 'Test',
            'email': 'test@example.com',
            'subject': 'invalid-choice',
            'message': 'Test',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': '',
        }
        form = InquiryForm(data)
        self.assertFalse(form.is_valid())

    def test_blank_data(self):
        form = InquiryForm({})
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
        self.assertIn('email', form.errors)
        self.assertIn('message', form.errors)
