from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.accounts.models import Profile
from apps.blog.models import BlogCategory, Post
from apps.careers.models import JobApplication, JobOpening
from apps.contact.models import Inquiry
from apps.core.models import SiteSetting
from apps.portfolio.models import Project
from apps.services.models import Service, ServiceCategory
from apps.testimonials.models import Testimonial

User = get_user_model()


class FullUserJourneyTests(TestCase):
    def test_registration_to_profile_update(self):
        register_data = {
            'email': 'journey@example.com',
            'full_name': 'Journey User',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        response = self.client.post(reverse('accounts:register'), register_data)
        self.assertRedirects(response, reverse('accounts:login'))

        user = User.objects.get(email='journey@example.com')
        self.assertFalse(user.is_active)

        # Activate user manually (simulates email verification)
        user.is_active = True
        user.save()

        login_data = {'username': 'journey@example.com', 'password': 'StrongPass123!'}
        response = self.client.post(reverse('accounts:login'), login_data)
        self.assertRedirects(response, reverse('accounts:profile'))

        profile_data = {
            'full_name': 'Journey Updated',
            'phone': '+1234567890',
            'bio': 'I love testing',
            'company': 'Test Corp',
            'designation': 'Tester',
            'city': 'Test City',
            'country': 'Test Country',
            'website': '',
            'linkedin_url': '',
            'github_url': '',
            'twitter_url': '',
        }
        response = self.client.post(reverse('accounts:profile'), profile_data)
        self.assertRedirects(response, reverse('accounts:profile'))

        user.refresh_from_db()
        self.assertEqual(user.full_name, 'Journey Updated')

        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.company, 'Test Corp')
        self.assertEqual(profile.city, 'Test City')


class BlogToCommentJourneyTests(TestCase):
    def test_create_post_and_comment(self):
        author = User.objects.create_user(email='author@example.com', password='test')
        category = BlogCategory.objects.create(name='Tech')
        post = Post.objects.create(
            category=category,
            author=author,
            title='Integration Post',
            content='Content for integration test',
            is_published=True,
        )

        response = self.client.get(reverse('blog:detail', kwargs={'slug': post.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Integration Post')

        comment_data = {
            'name': 'Commenter',
            'email': 'commenter@example.com',
            'body': 'This is an integration test comment!',
        }
        response = self.client.post(
            reverse('blog:detail', kwargs={'slug': post.slug}), comment_data
        )
        self.assertRedirects(
            response, reverse('blog:detail', kwargs={'slug': post.slug})
        )

        self.assertEqual(post.comments.count(), 1)
        comment = post.comments.first()
        self.assertEqual(comment.name, 'Commenter')
        self.assertFalse(comment.is_approved)


class ServiceToPortfolioJourneyTests(TestCase):
    def test_browse_services_and_portfolio(self):
        cat = ServiceCategory.objects.create(name='Web Dev')
        service = Service.objects.create(
            category=cat, title='Custom Web App', is_active=True
        )

        response = self.client.get(reverse('services:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Custom Web App')

        response = self.client.get(
            reverse('services:detail', kwargs={'slug': service.slug})
        )
        self.assertEqual(response.status_code, 200)

        project = Project.objects.create(title='Test Project', is_active=True)
        response = self.client.get(reverse('portfolio:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Project')

        response = self.client.get(
            reverse('portfolio:detail', kwargs={'slug': project.slug})
        )
        self.assertEqual(response.status_code, 200)


class CareerJourneyTests(TestCase):
    def test_job_application_flow(self):
        job = JobOpening.objects.create(
            title='Integration Engineer', department='Engineering', is_active=True
        )

        response = self.client.get(reverse('careers:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Integration Engineer')

        response = self.client.get(
            reverse('careers:detail', kwargs={'slug': job.slug})
        )
        self.assertEqual(response.status_code, 200)

        apply_data = {
            'full_name': 'Integration Applicant',
            'email': 'applicant@example.com',
            'phone': '+1234567890',
        }
        response = self.client.post(
            reverse('careers:apply', kwargs={'slug': job.slug}), apply_data
        )
        self.assertRedirects(
            response,
            reverse('careers:application_status', kwargs={'application_id': 1}),
        )

        app = JobApplication.objects.get(email='applicant@example.com')
        self.assertEqual(app.job, job)
        self.assertEqual(app.status, 'pending')

        status_url = reverse(
            'careers:application_status', kwargs={'application_id': app.id}
        )
        response = self.client.get(status_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Integration Applicant')


@override_settings(DEBUG=True)
class ContactInquiryTests(TestCase):
    def test_contact_form_submission(self):
        response = self.client.post(reverse('contact:contact'), {
            'name': 'Integration Inquiry',
            'email': 'inquiry@example.com',
            'subject': 'project',
            'message': 'I want to build a website.',
            'honeypot': '',
            'timestamp': '',
            'recaptcha_token': '',
        })
        self.assertRedirects(response, reverse('contact:contact'))

        inquiry = Inquiry.objects.get(email='inquiry@example.com')
        self.assertEqual(inquiry.name, 'Integration Inquiry')
        self.assertEqual(inquiry.subject, 'project')


class DashboardStatsTests(TestCase):
    def test_dashboard_counts(self):
        staff = User.objects.create_user(
            email='admin@example.com', password='test', is_staff=True
        )
        self.client.force_login(staff)

        Project.objects.create(title='Dashboard Project', is_active=True)
        Project.objects.create(title='Featured Project', is_featured=True)
        Post.objects.create(
            title='Dashboard Post',
            author=staff,
            is_published=True,
        )
        Testimonial.objects.create(
            client_name='Dashboard Client', content='Great!', is_approved=True
        )

        response = self.client.get(reverse('dashboard:index'))
        ctx = response.context
        self.assertEqual(ctx['total_users'], 1)
        self.assertEqual(ctx['total_projects'], 2)
        self.assertEqual(ctx['active_projects'], 2)
        self.assertEqual(ctx['featured_projects'], 1)
        self.assertEqual(ctx['total_posts'], 1)
        self.assertEqual(ctx['published_posts'], 1)
        self.assertEqual(ctx['total_testimonials'], 1)


class SiteSettingContextTests(TestCase):
    def test_site_settings_in_context(self):
        SiteSetting.objects.create(
            site_name='VTech Test',
            tagline='We test things',
        )
        response = self.client.get(reverse('core:home'))
        self.assertContains(response, 'VTech Test')
