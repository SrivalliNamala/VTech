from django.test import TestCase

from apps.testimonials.models import Testimonial


class TestimonialModelTests(TestCase):
    def test_create_testimonial(self):
        testimonial = Testimonial.objects.create(
            client_name='John Doe',
            company='Acme Corp',
            content='Great service!',
            rating=5,
        )
        expected = 'John Doe - Acme Corp'
        self.assertEqual(str(testimonial), expected)
        self.assertFalse(testimonial.is_approved)
        self.assertFalse(testimonial.display_on_homepage)

    def test_default_rating(self):
        testimonial = Testimonial.objects.create(
            client_name='Jane',
            content='Excellent!',
        )
        self.assertEqual(testimonial.rating, 5)

    def test_rating_range(self):
        testimonial = Testimonial.objects.create(
            client_name='Test',
            content='OK',
            rating=3,
        )
        self.assertEqual(testimonial.rating, 3)
