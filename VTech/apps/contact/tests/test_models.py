from django.test import TestCase

from apps.contact.models import Inquiry


class InquiryModelTests(TestCase):
    def test_create_inquiry(self):
        inquiry = Inquiry.objects.create(
            name='John Doe',
            email='john@example.com',
            subject='general',
            message='Hello, I have a question.',
        )
        expected = f"John Doe - {inquiry.get_subject_display()}"
        self.assertEqual(str(inquiry), expected)
        self.assertFalse(inquiry.is_read)
        self.assertFalse(inquiry.is_spam)

    def test_subject_choices(self):
        inquiry = Inquiry.objects.create(
            name='Jane',
            email='jane@example.com',
            subject='project',
            message='Project discussion',
        )
        self.assertEqual(inquiry.subject, 'project')
        self.assertEqual(inquiry.get_subject_display(), 'Project Discussion')

    def test_default_subject(self):
        inquiry = Inquiry.objects.create(
            name='Test',
            email='test@example.com',
            message='Test',
        )
        self.assertEqual(inquiry.subject, Inquiry.Subject.GENERAL)
