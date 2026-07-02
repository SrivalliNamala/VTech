from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import DetailView, FormView, ListView, TemplateView
from django_ratelimit.decorators import ratelimit

from apps.core.seo import SEOMixin
from .forms import JobApplicationForm
from .models import JobOpening, JobApplication
from .utils import send_application_acknowledgement, send_application_notification


@method_decorator(cache_page(900), name='dispatch')
class JobListView(ListView):
    model = JobOpening
    template_name = 'careers/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 9

    def get_queryset(self):
        qs = JobOpening.objects.filter(is_active=True)
        q = self.request.GET.get('q')
        job_type = self.request.GET.get('type')
        department = self.request.GET.get('department')

        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(department__icontains=q) |
                Q(location__icontains=q) |
                Q(description__icontains=q)
            )
        if job_type:
            qs = qs.filter(job_type=job_type)
        if department:
            qs = qs.filter(department__iexact=department)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['current_query'] = self.request.GET.get('q', '')
        ctx['current_type'] = self.request.GET.get('type', '')
        ctx['current_department'] = self.request.GET.get('department', '')
        ctx['departments'] = (
            JobOpening.objects.filter(is_active=True)
            .values_list('department', flat=True)
            .exclude(department='')
            .distinct()
            .order_by('department')
        )
        ctx['job_types'] = JobOpening.JobType.choices
        return ctx


@method_decorator(cache_page(900), name='dispatch')
class JobDetailView(SEOMixin, DetailView):
    model = JobOpening
    template_name = 'careers/job_detail.html'
    context_object_name = 'job'
    slug_field = 'slug'

    def get_queryset(self):
        return JobOpening.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['related_jobs'] = (
            JobOpening.objects.filter(is_active=True)
            .exclude(pk=self.object.pk)
            .filter(
                Q(department=self.object.department) |
                Q(job_type=self.object.job_type)
            )[:3]
        )
        return ctx


@method_decorator(ratelimit(key='ip', rate='5/h', method='POST', block=True), name='dispatch')
class JobApplicationCreateView(FormView):
    form_class = JobApplicationForm
    template_name = 'careers/apply.html'

    def dispatch(self, request, *args, **kwargs):
        self.job = get_object_or_404(JobOpening, slug=self.kwargs['slug'], is_active=True)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['job'] = self.job
        return ctx

    def form_valid(self, form):
        application = form.save(commit=False)
        application.job = self.job
        application.save()

        send_application_notification(application)
        send_application_acknowledgement(application)

        messages.success(
            self.request,
            f'Application submitted successfully! Your application ID is {application.id}. '
            'Check your email for confirmation, or track your status anytime.',
        )
        return redirect('careers:application_status', application_id=application.id)

    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return self.render_to_response(self.get_context_data(form=form))


class ApplicationStatusView(TemplateView):
    template_name = 'careers/application_status.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        application_id = kwargs.get('application_id')
        email = self.request.GET.get('email')
        lookup_result = None

        if application_id:
            lookup_result = get_object_or_404(JobApplication, id=application_id)
            ctx['application'] = lookup_result
        elif email:
            applications = JobApplication.objects.filter(email__iexact=email).select_related('job')
            ctx['applications'] = applications
            ctx['lookup_email'] = email
            if not applications:
                ctx['no_results'] = True

        return ctx
