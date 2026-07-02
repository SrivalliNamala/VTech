from django.test import TestCase

from apps.faq.models import FAQ, FAQCategory


class FAQCategoryModelTests(TestCase):
    def test_create_category(self):
        cat = FAQCategory.objects.create(name='General')
        self.assertEqual(str(cat), 'General')
        self.assertTrue(cat.is_active)

    def test_unique_name(self):
        FAQCategory.objects.create(name='Billing')
        with self.assertRaises(Exception):
            FAQCategory.objects.create(name='Billing')

    def test_ordering(self):
        c1 = FAQCategory.objects.create(name='B', order=2)
        c2 = FAQCategory.objects.create(name='A', order=1)
        qs = FAQCategory.objects.all()
        self.assertEqual(qs[0], c2)
        self.assertEqual(qs[1], c1)


class FAQModelTests(TestCase):
    def setUp(self):
        self.category = FAQCategory.objects.create(name='Support')

    def test_create_faq(self):
        faq = FAQ.objects.create(
            category=self.category,
            question='How to reset password?',
            answer='Go to settings.',
        )
        self.assertEqual(str(faq), 'How to reset password?')
        self.assertTrue(faq.is_published)

    def test_faq_without_category(self):
        faq = FAQ.objects.create(
            question='Uncategorized question?',
            answer='Answer here.',
        )
        self.assertIsNone(faq.category)

    def test_faq_ordering(self):
        f1 = FAQ.objects.create(question='B', order=2)
        f2 = FAQ.objects.create(question='A', order=1)
        qs = FAQ.objects.all()
        self.assertEqual(qs[0], f2)
        self.assertEqual(qs[1], f1)
