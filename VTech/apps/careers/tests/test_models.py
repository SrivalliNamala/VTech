from django.test import TestCase

from apps.careers.models import JobApplication, JobOpening


class JobOpeningModelTests(TestCase):
    def test_create_job_opening(self):
        job = JobOpening.objects.create(
            title='Software Engineer',
            location='Remote',
            department='Engineering',
            job_type='full_time',
            experience_level='mid',
        )
        self.assertEqual(str(job), 'Software Engineer - Remote')
        self.assertEqual(job.slug, 'software-engineer')
        self.assertTrue(job.is_active)
        self.assertEqual(job.vacancies, 1)

    def test_slug_auto_generated(self):
        job = JobOpening.objects.create(title='DevOps Engineer')
        self.assertEqual(job.slug, 'devops-engineer')

    def test_job_type_choices(self):
        job = JobOpening.objects.create(
            title='Intern',
            job_type=JobOpening.JobType.INTERNSHIP,
        )
        self.assertEqual(job.job_type, 'internship')

    def test_experience_level_choices(self):
        job = JobOpening.objects.create(
            title='Senior Dev',
            experience_level=JobOpening.ExperienceLevel.SENIOR,
        )
        self.assertEqual(job.experience_level, 'senior')


class JobApplicationModelTests(TestCase):
    def setUp(self):
        self.job = JobOpening.objects.create(title='Developer')

    def test_create_application(self):
        app = JobApplication.objects.create(
            job=self.job,
            full_name='John Applicant',
            email='john@example.com',
            phone='+1234567890',
        )
        expected = f"John Applicant - Developer ({app.get_status_display()})"
        self.assertEqual(str(app), expected)
        self.assertEqual(app.status, 'pending')

    def test_status_default(self):
        app = JobApplication.objects.create(
            job=self.job,
            full_name='Jane',
            email='jane@example.com',
        )
        self.assertEqual(app.status, JobApplication.Status.PENDING)
