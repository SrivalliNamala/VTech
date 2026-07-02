import io
import csv

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.blog.models import Post
from apps.careers.models import JobApplication, JobOpening
from apps.contact.models import Inquiry
from apps.portfolio.models import Project

User = get_user_model()


class StaffRequiredMixinTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            email='staff@example.com', password='test', is_staff=True
        )
        self.user = User.objects.create_user(
            email='user@example.com', password='test'
        )

    def test_dashboard_requires_staff(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_allows_staff(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard/dashboard.html')

    def test_dashboard_context(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('dashboard:index'))
        ctx = response.context
        self.assertIn('total_users', ctx)
        self.assertIn('active_users', ctx)
        self.assertIn('total_projects', ctx)
        self.assertIn('total_posts', ctx)
        self.assertIn('total_inquiries', ctx)
        self.assertIn('total_applications', ctx)
        self.assertIn('total_testimonials', ctx)


class ExportCSVTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            email='staff@example.com', password='test', is_staff=True
        )
        self.client.force_login(self.staff)

    def test_export_users_csv(self):
        User.objects.create_user(email='export@example.com', password='test')
        response = self.client.get(reverse('dashboard:export_users'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['content-type'], 'text/csv')
        content = response.content.decode('utf-8')
        self.assertIn('Email', content)
        self.assertIn('export@example.com', content)

    def test_export_inquiries_csv(self):
        Inquiry.objects.create(
            name='Test', email='test@example.com', subject='general', message='Hi'
        )
        response = self.client.get(reverse('dashboard:export_inquiries'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn('Name', content)
        self.assertIn('Test', content)

    def test_export_applications_csv(self):
        job = JobOpening.objects.create(title='Developer')
        JobApplication.objects.create(
            job=job, full_name='Applicant', email='app@example.com'
        )
        response = self.client.get(reverse('dashboard:export_applications'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn('Applicant', content)

    def test_export_projects_csv(self):
        Project.objects.create(title='Exported Project')
        response = self.client.get(reverse('dashboard:export_projects'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn('Exported Project', content)
