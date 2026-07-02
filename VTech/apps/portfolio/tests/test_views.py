from django.test import TestCase
from django.urls import reverse

from apps.portfolio.models import Project, Technology


class PortfolioListViewTests(TestCase):
    def setUp(self):
        self.tech = Technology.objects.create(name='Python')
        self.project = Project.objects.create(
            title='Portfolio Project',
            is_active=True,
        )
        self.project.technologies.add(self.tech)
        self.inactive = Project.objects.create(title='Hidden', is_active=False)

    def test_portfolio_list_loads(self):
        response = self.client.get(reverse('portfolio:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'portfolio/portfolio_list.html')

    def test_portfolio_list_shows_active_only(self):
        response = self.client.get(reverse('portfolio:list'))
        self.assertContains(response, 'Portfolio Project')
        self.assertNotContains(response, 'Hidden')

    def test_portfolio_list_filter_by_technology(self):
        response = self.client.get(reverse('portfolio:list'), {'technology': self.tech.slug})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Portfolio Project')


class PortfolioDetailViewTests(TestCase):
    def setUp(self):
        self.project = Project.objects.create(
            title='Detail Project',
            is_active=True,
        )

    def test_portfolio_detail_loads(self):
        response = self.client.get(
            reverse('portfolio:detail', kwargs={'slug': self.project.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'portfolio/portfolio_detail.html')

    def test_portfolio_detail_404_for_inactive(self):
        self.project.is_active = False
        self.project.save()
        response = self.client.get(
            reverse('portfolio:detail', kwargs={'slug': self.project.slug})
        )
        self.assertEqual(response.status_code, 404)

    def test_portfolio_detail_context(self):
        response = self.client.get(
            reverse('portfolio:detail', kwargs={'slug': self.project.slug})
        )
        self.assertIn('project', response.context)
        self.assertIn('related_projects', response.context)
        self.assertIn('gallery', response.context)
