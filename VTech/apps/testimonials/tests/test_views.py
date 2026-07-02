from django.test import TestCase
from django.urls import reverse

from apps.testimonials.models import Testimonial


class TestimonialListViewTests(TestCase):
    def setUp(self):
        self.approved = Testimonial.objects.create(
            client_name='Happy Client',
            content='Great!',
            is_approved=True,
        )
        self.pending = Testimonial.objects.create(
            client_name='Pending',
            content='Waiting',
            is_approved=False,
        )

    def test_testimonial_list_loads(self):
        response = self.client.get(reverse('testimonials:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'testimonials/testimonial_list.html')

    def test_testimonial_list_shows_approved_only(self):
        response = self.client.get(reverse('testimonials:list'))
        self.assertContains(response, 'Happy Client')
        self.assertNotContains(response, 'Pending')
