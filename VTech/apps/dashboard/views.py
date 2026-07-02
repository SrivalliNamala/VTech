import csv
from collections import Counter, defaultdict
from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncYear
from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import TemplateView, View

from apps.accounts.models import CustomUser
from apps.blog.models import Post
from apps.careers.models import JobApplication
from apps.contact.models import Inquiry
from apps.portfolio.models import Project, Technology
from apps.testimonials.models import Testimonial


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class DashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        now = timezone.now()
        twelve_months_ago = now - timedelta(days=365)

        # Core counts
        ctx['total_users'] = CustomUser.objects.count()
        ctx['active_users'] = CustomUser.objects.filter(is_active=True).count()
        ctx['staff_users'] = CustomUser.objects.filter(is_staff=True).count()
        ctx['total_projects'] = Project.objects.count()
        ctx['active_projects'] = Project.objects.filter(is_active=True).count()
        ctx['featured_projects'] = Project.objects.filter(is_featured=True).count()
        ctx['total_posts'] = Post.objects.count()
        ctx['published_posts'] = Post.objects.filter(is_published=True).count()
        ctx['total_inquiries'] = Inquiry.objects.count()
        ctx['unread_inquiries'] = Inquiry.objects.filter(is_read=False).count()
        ctx['spam_inquiries'] = Inquiry.objects.filter(is_spam=True).count()
        ctx['total_applications'] = JobApplication.objects.count()
        ctx['pending_applications'] = JobApplication.objects.filter(status='pending').count()
        ctx['total_testimonials'] = Testimonial.objects.count()
        ctx['pending_testimonials'] = Testimonial.objects.filter(is_approved=False).count()

        # Recent items
        ctx['recent_inquiries'] = Inquiry.objects.select_related().order_by('-created_at')[:5]
        ctx['recent_applications'] = JobApplication.objects.select_related('job').order_by('-applied_at')[:5]
        ctx['recent_posts'] = Post.objects.select_related('author', 'category').order_by('-created_at')[:5]

        # User growth (monthly for last 12 months)
        user_monthly = (
            CustomUser.objects.filter(date_joined__gte=twelve_months_ago)
            .annotate(month=TruncMonth('date_joined'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        user_labels = []
        user_counts = []
        for entry in user_monthly:
            user_labels.append(entry['month'].strftime('%b %Y'))
            user_counts.append(entry['count'])
        ctx['user_chart_labels'] = user_labels
        ctx['user_chart_data'] = user_counts

        # Inquiries by subject
        subject_counts = Inquiry.objects.values('subject').annotate(count=Count('id')).order_by('-count')
        ctx['inquiry_subject_labels'] = [s['subject'].replace('_', ' ').title() for s in subject_counts]
        ctx['inquiry_subject_data'] = [s['count'] for s in subject_counts]

        # Applications by status
        status_counts = JobApplication.objects.values('status').annotate(count=Count('id')).order_by('-count')
        ctx['app_status_labels'] = [dict(JobApplication.Status.choices).get(s['status'], s['status']).title() for s in status_counts]
        ctx['app_status_data'] = [s['count'] for s in status_counts]

        # Posts by month (last 12 months)
        post_monthly = (
            Post.objects.filter(created_at__gte=twelve_months_ago)
            .annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        post_labels = []
        post_counts = []
        for entry in post_monthly:
            post_labels.append(entry['month'].strftime('%b %Y'))
            post_counts.append(entry['count'])
        ctx['post_chart_labels'] = post_labels
        ctx['post_chart_data'] = post_counts

        # Projects by technology
        tech_counts = Technology.objects.annotate(project_count=Count('projects')).filter(project_count__gt=0).order_by('-project_count')
        ctx['tech_labels'] = [t.name for t in tech_counts]
        ctx['tech_data'] = [t.project_count for t in tech_counts]

        # Portfolio completion by year
        year_counts = (
            Project.objects.filter(completion_date__isnull=False)
            .annotate(year=TruncYear('completion_date'))
            .values('year')
            .annotate(count=Count('id'))
            .order_by('year')
        )
        ctx['portfolio_year_labels'] = [e['year'].strftime('%Y') for e in year_counts]
        ctx['portfolio_year_data'] = [e['count'] for e in year_counts]

        return ctx


class ExportCSVView(StaffRequiredMixin, View):
    model = None
    filename = 'export.csv'
    fields = []
    field_labels = {}

    def get_queryset(self):
        return self.model.objects.all()

    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.filename}"'
        writer = csv.writer(response)
        writer.writerow([self.field_labels.get(f, f.replace('_', ' ').title()) for f in self.fields])
        for obj in self.get_queryset():
            row = []
            for field in self.fields:
                val = getattr(obj, field, '')
                if callable(val):
                    val = val()
                row.append(str(val) if val is not None else '')
            writer.writerow(row)
        return response


class ExportUsersCSV(ExportCSVView):
    model = CustomUser
    filename = 'vtech_users.csv'
    fields = ['email', 'full_name', 'phone', 'is_active', 'is_staff', 'is_approved', 'date_joined']
    field_labels = {'full_name': 'Full Name', 'is_active': 'Active', 'is_staff': 'Staff', 'is_approved': 'Approved', 'date_joined': 'Date Joined'}

    def get_queryset(self):
        return CustomUser.objects.all().order_by('-date_joined')


class ExportInquiriesCSV(ExportCSVView):
    model = Inquiry
    filename = 'vtech_inquiries.csv'
    fields = ['name', 'email', 'phone', 'company', 'subject', 'message', 'is_read', 'is_spam', 'created_at']
    field_labels = {'is_read': 'Read', 'is_spam': 'Spam', 'created_at': 'Date'}

    def get_queryset(self):
        return Inquiry.objects.all().order_by('-created_at')

    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.filename}"'
        writer = csv.writer(response)
        writer.writerow([self.field_labels.get(f, f.replace('_', ' ').title()) for f in self.fields])
        for obj in self.get_queryset():
            row = []
            for field in self.fields:
                val = getattr(obj, field, '')
                if callable(val):
                    val = val()
                if field == 'subject':
                    val = obj.get_subject_display()
                row.append(str(val) if val is not None else '')
            writer.writerow(row)
        return response


class ExportApplicationsCSV(ExportCSVView):
    model = JobApplication
    filename = 'vtech_applications.csv'
    fields = ['full_name', 'email', 'phone', 'job', 'status', 'applied_at']
    field_labels = {'full_name': 'Full Name', 'applied_at': 'Applied At'}

    def get_queryset(self):
        return JobApplication.objects.select_related('job').all().order_by('-applied_at')

    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.filename}"'
        writer = csv.writer(response)
        writer.writerow([self.field_labels.get(f, f.replace('_', ' ').title()) for f in self.fields])
        for obj in self.get_queryset():
            row = []
            for field in self.fields:
                val = getattr(obj, field, '')
                if callable(val):
                    val = val()
                if field == 'job':
                    val = obj.job.title
                elif field == 'status':
                    val = obj.get_status_display()
                row.append(str(val) if val is not None else '')
            writer.writerow(row)
        return response


class ExportProjectsCSV(ExportCSVView):
    model = Project
    filename = 'vtech_projects.csv'
    fields = ['title', 'client', 'duration', 'completion_date', 'is_active', 'is_featured', 'created_at']
    field_labels = {'completion_date': 'Completed', 'is_active': 'Active', 'is_featured': 'Featured', 'created_at': 'Created'}

    def get_queryset(self):
        return Project.objects.all().order_by('-created_at')
