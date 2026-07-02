from django.test import TestCase
from django.urls import reverse

from apps.careers.models import JobApplication, JobOpening


class JobListViewTests(TestCase):
    def setUp(self):
        self.job = JobOpening.objects.create(
            title='Software Engineer',
            department='Engineering',
            location='Remote',
            is_active=True,
        )
        self.inactive = JobOpening.objects.create(
            title='Hidden Job',
            is_active=False,
        )

    def test_job_list_loads(self):
        response = self.client.get(reverse('careers:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'careers/job_list.html')

    def test_job_list_shows_active_only(self):
        response = self.client.get(reverse('careers:list'))
        self.assertContains(response, 'Software Engineer')
        self.assertNotContains(response, 'Hidden Job')

    def test_job_list_filter_by_type(self):
        response = self.client.get(reverse('careers:list'), {'type': 'full_time'})
        self.assertEqual(response.status_code, 200)


class JobDetailViewTests(TestCase):
    def setUp(self):
        self.job = JobOpening.objects.create(
            title='Frontend Developer',
            is_active=True,
        )

    def test_job_detail_loads(self):
        response = self.client.get(
            reverse('careers:detail', kwargs={'slug': self.job.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'careers/job_detail.html')

    def test_job_detail_404_for_inactive(self):
        self.job.is_active = False
        self.job.save()
        response = self.client.get(
            reverse('careers:detail', kwargs={'slug': self.job.slug})
        )
        self.assertEqual(response.status_code, 404)

    def test_job_detail_context(self):
        response = self.client.get(
            reverse('careers:detail', kwargs={'slug': self.job.slug})
        )
        self.assertIn('job', response.context)
        self.assertIn('related_jobs', response.context)


class JobApplicationCreateViewTests(TestCase):
    def setUp(self):
        self.job = JobOpening.objects.create(
            title='Backend Developer',
            is_active=True,
        )

    def test_apply_page_loads(self):
        response = self.client.get(
            reverse('careers:apply', kwargs={'slug': self.job.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'careers/apply.html')


class ApplicationStatusViewTests(TestCase):
    def setUp(self):
        self.job = JobOpening.objects.create(title='Dev')
        self.app = JobApplication.objects.create(
            job=self.job,
            full_name='Test User',
            email='test@example.com',
        )

    def test_status_by_id(self):
        response = self.client.get(
            reverse('careers:application_status', kwargs={'application_id': self.app.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('application', response.context)

    def test_status_lookup_by_email(self):
        response = self.client.get(
            reverse('careers:status_lookup'), {'email': 'test@example.com'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('applications', response.context)

    def test_status_lookup_no_results(self):
        response = self.client.get(
            reverse('careers:status_lookup'), {'email': 'nobody@example.com'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context.get('no_results'))
