from django.test import TestCase
from django.urls import reverse

from apps.services.models import Service, ServiceCategory


class ServiceListViewTests(TestCase):
    def setUp(self):
        self.category = ServiceCategory.objects.create(name='Dev')
        self.service = Service.objects.create(
            category=self.category,
            title='Web Dev',
            is_active=True,
        )
        self.inactive_service = Service.objects.create(
            category=self.category,
            title='Inactive',
            is_active=False,
        )

    def test_service_list_loads(self):
        response = self.client.get(reverse('services:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services/service_list.html')

    def test_service_list_shows_active_only(self):
        response = self.client.get(reverse('services:list'))
        self.assertContains(response, 'Web Dev')
        self.assertNotContains(response, 'Inactive')

    def test_service_list_filter_by_category(self):
        response = self.client.get(reverse('services:list'), {'category': self.category.slug})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Web Dev')


class ServiceDetailViewTests(TestCase):
    def setUp(self):
        self.category = ServiceCategory.objects.create(name='Dev')
        self.service = Service.objects.create(
            category=self.category,
            title='Web Dev Detail',
            is_active=True,
        )

    def test_service_detail_loads(self):
        response = self.client.get(reverse('services:detail', kwargs={'slug': self.service.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services/service_detail.html')

    def test_service_detail_404_for_inactive(self):
        self.service.is_active = False
        self.service.save()
        response = self.client.get(reverse('services:detail', kwargs={'slug': self.service.slug}))
        self.assertEqual(response.status_code, 404)

    def test_service_detail_context(self):
        response = self.client.get(reverse('services:detail', kwargs={'slug': self.service.slug}))
        self.assertIn('service', response.context)
        self.assertIn('related_services', response.context)
