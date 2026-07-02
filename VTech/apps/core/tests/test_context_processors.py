from django.test import TestCase
from django.test.client import RequestFactory

from apps.core.context_processors import site_settings
from apps.core.models import SiteSetting


class SiteSettingsContextProcessorTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_returns_empty_when_no_settings(self):
        request = self.factory.get('/')
        ctx = site_settings(request)
        self.assertIn('site_settings', ctx)
        self.assertIsNone(ctx['site_settings'])

    def test_returns_site_settings(self):
        SiteSetting.objects.create(site_name='TestSite')
        request = self.factory.get('/')
        ctx = site_settings(request)
        self.assertIsNotNone(ctx['site_settings'])
        self.assertEqual(ctx['site_settings'].site_name, 'TestSite')
