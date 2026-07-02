from django.test import TestCase

from apps.services.models import Service, ServiceCategory, ServiceFeature


class ServiceCategoryModelTests(TestCase):
    def test_create_category(self):
        cat = ServiceCategory.objects.create(name='Web Development')
        self.assertEqual(str(cat), 'Web Development')
        self.assertEqual(cat.slug, 'web-development')
        self.assertTrue(cat.is_active)

    def test_slug_auto_generated(self):
        cat = ServiceCategory.objects.create(name='Mobile Apps')
        self.assertEqual(cat.slug, 'mobile-apps')

    def test_ordering(self):
        c1 = ServiceCategory.objects.create(name='B', order=2)
        c2 = ServiceCategory.objects.create(name='A', order=1)
        qs = ServiceCategory.objects.all()
        self.assertEqual(qs[0], c2)
        self.assertEqual(qs[1], c1)


class ServiceModelTests(TestCase):
    def setUp(self):
        self.category = ServiceCategory.objects.create(name='Dev')

    def test_create_service(self):
        service = Service.objects.create(
            category=self.category,
            title='Custom Software',
            short_description='We build software',
        )
        self.assertEqual(str(service), 'Custom Software')
        self.assertEqual(service.slug, 'custom-software')
        self.assertTrue(service.is_active)

    def test_slug_auto_generated(self):
        service = Service.objects.create(category=self.category, title='Data Analytics')
        self.assertEqual(service.slug, 'data-analytics')

    def test_ordering(self):
        s1 = Service.objects.create(category=self.category, title='B', order=2)
        s2 = Service.objects.create(category=self.category, title='A', order=1)
        qs = Service.objects.all()
        self.assertEqual(qs[0], s2)
        self.assertEqual(qs[1], s1)


class ServiceFeatureModelTests(TestCase):
    def setUp(self):
        cat = ServiceCategory.objects.create(name='Dev')
        self.service = Service.objects.create(category=cat, title='Web Dev')

    def test_create_feature(self):
        feature = ServiceFeature.objects.create(
            service=self.service,
            title='Responsive Design',
            description='Mobile friendly',
        )
        self.assertEqual(str(feature), 'Responsive Design')
        self.assertEqual(feature.service, self.service)

    def test_feature_ordering(self):
        f1 = ServiceFeature.objects.create(service=self.service, title='B', order=2)
        f2 = ServiceFeature.objects.create(service=self.service, title='A', order=1)
        qs = ServiceFeature.objects.all()
        self.assertEqual(qs[0], f2)
        self.assertEqual(qs[1], f1)
