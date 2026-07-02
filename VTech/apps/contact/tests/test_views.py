from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(DEBUG=True)
class ContactViewTests(TestCase):
    def test_contact_page_loads(self):
        response = self.client.get(reverse('contact:contact'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/contact.html')

    def test_contact_form_submission(self):
        response = self.client.post(reverse('contact:contact'), {
            'name': 'John Doe',
            'email': 'john@example.com',
            'subject': 'general',
            'message': 'Hello, I would like to discuss a project.',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': '',
        })
        self.assertRedirects(response, reverse('contact:contact'))
        from apps.contact.models import Inquiry
        self.assertEqual(Inquiry.objects.count(), 1)
