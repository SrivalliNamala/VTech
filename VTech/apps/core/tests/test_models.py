from django.test import TestCase

from apps.core.models import SiteSetting, ContactInfo, NewsletterSubscriber


class SiteSettingModelTests(TestCase):
    def test_create_site_setting(self):
        setting = SiteSetting.objects.create(
            site_name='VTech',
            tagline='Software Solutions',
            email='info@vtech.com',
            phone='+1234567890',
            footer_text='Footer',
            copyright_text='© VTech',
        )
        self.assertEqual(str(setting), 'VTech')
        self.assertEqual(setting.site_name, 'VTech')
        self.assertEqual(setting.tagline, 'Software Solutions')

    def test_site_setting_defaults(self):
        setting = SiteSetting.objects.create()
        self.assertEqual(setting.site_name, 'VTech')
        self.assertEqual(setting.description, '')
        self.assertEqual(setting.footer_text, '')


class ContactInfoModelTests(TestCase):
    def test_create_contact_info(self):
        contact = ContactInfo.objects.create(
            label='Head Office',
            address='123 Main St',
            phone='+1234567890',
            email='office@vtech.com',
            is_primary=True,
            order=1,
        )
        self.assertEqual(
            str(contact), f"Head Office - {contact.phone or contact.email}"
        )
        self.assertTrue(contact.is_primary)

    def test_contact_info_ordering(self):
        c1 = ContactInfo.objects.create(label='B', order=2)
        c2 = ContactInfo.objects.create(label='A', order=1)
        qs = ContactInfo.objects.all()
        self.assertEqual(qs[0], c2)
        self.assertEqual(qs[1], c1)


class NewsletterSubscriberModelTests(TestCase):
    def test_create_subscriber(self):
        sub = NewsletterSubscriber.objects.create(email='sub@example.com')
        self.assertEqual(str(sub), 'sub@example.com')
        self.assertTrue(sub.is_active)
        self.assertIsNotNone(sub.subscribed_at)
        self.assertIsNone(sub.unsubscribed_at)

    def test_unique_email(self):
        NewsletterSubscriber.objects.create(email='unique@example.com')
        with self.assertRaises(Exception):
            NewsletterSubscriber.objects.create(email='unique@example.com')

    def test_subscriber_ordering(self):
        s1 = NewsletterSubscriber.objects.create(email='first@example.com')
        s2 = NewsletterSubscriber.objects.create(email='second@example.com')
        qs = NewsletterSubscriber.objects.all()
        self.assertEqual(qs[0], s2)
        self.assertEqual(qs[1], s1)
