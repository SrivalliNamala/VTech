from django.contrib.auth import get_user_model
from django.test import TestCase, RequestFactory
from django.urls import reverse

from apps.core.views import (
    BlogView, CareersView, PortfolioView, ServicesView,
)

User = get_user_model()


class HomeViewTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/home.html')

    def test_home_page_has_context(self):
        response = self.client.get(reverse('core:home'))
        self.assertIn('services', response.context)
        self.assertIn('stats', response.context)
        self.assertIn('projects', response.context)
        self.assertIn('testimonials', response.context)
        self.assertIn('latest_posts', response.context)


class AboutViewTests(TestCase):
    def test_about_page_loads(self):
        response = self.client.get(reverse('core:about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/about.html')


class FAQViewTests(TestCase):
    def test_faq_page_loads(self):
        response = self.client.get(reverse('core:faq'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/faq.html')


class ServicesRedirectViewTests(TestCase):
    def test_services_redirects(self):
        request = RequestFactory().get('/services/')
        response = ServicesView.as_view()(request)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('services:list'))


class PortfolioRedirectViewTests(TestCase):
    def test_portfolio_redirects(self):
        request = RequestFactory().get('/portfolio/')
        response = PortfolioView.as_view()(request)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('portfolio:list'))


class BlogRedirectViewTests(TestCase):
    def test_blog_redirects(self):
        request = RequestFactory().get('/blog/')
        response = BlogView.as_view()(request)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('blog:list'))


class CareersRedirectViewTests(TestCase):
    def test_careers_redirects(self):
        request = RequestFactory().get('/careers/')
        response = CareersView.as_view()(request)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('careers:list'))


class RobotsTxtTests(TestCase):
    def test_robots_txt(self):
        response = self.client.get(reverse('robots'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['content-type'], 'text/plain')
        self.assertContains(response, 'User-agent: *')
        self.assertContains(response, 'Disallow: /admin/')
        self.assertContains(response, 'Sitemap:')


class NewsletterSignupViewTests(TestCase):
    def test_get_redirects_to_home(self):
        response = self.client.get(reverse('core:newsletter'))
        self.assertRedirects(response, reverse('core:home'))

    def test_valid_subscription(self):
        response = self.client.post(reverse('core:newsletter'), {
            'email': 'newsletter@example.com',
        })
        self.assertRedirects(response, reverse('core:home'))
        from apps.core.models import NewsletterSubscriber
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)
