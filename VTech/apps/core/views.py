from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page, never_cache
from django.views.generic import TemplateView, ListView, FormView
from django_ratelimit.decorators import ratelimit

from ..contact.forms import InquiryForm

from ..blog.models import Post
from ..careers.models import JobOpening

from ..faq.models import FAQ, FAQCategory
from ..portfolio.models import Project, Technology
from ..services.models import Service, ServiceCategory
from ..testimonials.models import Testimonial

from .forms import NewsletterForm
from .models import ContactInfo, SiteSetting


@method_decorator(cache_page(300), name='get')
class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['site_settings'] = SiteSetting.objects.first()
        ctx['services'] = Service.objects.filter(is_active=True).select_related('category')[:6]
        ctx['stats'] = [
            {'value': '100+', 'label': 'Projects Delivered'},
            {'value': '50+', 'label': 'Happy Clients'},
            {'value': '8+', 'label': 'Years Experience'},
            {'value': '30+', 'label': 'Team Members'},
        ]
        ctx['technologies'] = Technology.objects.filter(is_active=True)
        ctx['projects'] = Project.objects.filter(is_active=True, is_featured=True).prefetch_related('technologies')[:3]
        ctx['testimonials'] = Testimonial.objects.filter(is_approved=True, display_on_homepage=True)
        ctx['clients'] = (
            Project.objects.filter(is_active=True)
            .exclude(client='')
            .values_list('client', flat=True)
            .distinct()[:8]
        )
        ctx['latest_posts'] = Post.objects.filter(is_published=True).select_related('category', 'author')[:3]
        ctx['contact_infos'] = ContactInfo.objects.filter(is_primary=True)[:3]
        ctx['inquiry_form'] = InquiryForm()
        ctx['newsletter_form'] = NewsletterForm()
        return ctx

    @method_decorator(ratelimit(key='ip', rate='5/10m', method='POST', block=True))
    def post(self, request, *args, **kwargs):
        if 'newsletter' in request.POST:
            form = NewsletterForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Thank you for subscribing to our newsletter!')
            else:
                for error in form.errors.values():
                    messages.error(request, error)
        elif 'inquiry' in request.POST:
            form = InquiryForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Thank you for your message! We will get back to you shortly.')
            else:
                messages.error(request, 'Please correct the errors below.')
        return redirect('core:home')


@method_decorator(ratelimit(key='ip', rate='3/h', method='POST', block=True), name='dispatch')
class NewsletterSignupView(FormView):
    form_class = NewsletterForm
    success_url = reverse_lazy('core:home')

    def get(self, request, *args, **kwargs):
        return redirect('core:home')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Thank you for subscribing to our newsletter!')
        return super().form_valid(form)

    def form_invalid(self, form):
        for error in form.errors.values():
            messages.error(self.request, error)
        return redirect(self.success_url)


class AboutView(TemplateView):
    template_name = 'core/about.html'


class ServicesView(TemplateView):
    template_name = 'core/services.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ServiceCategory.objects.filter(is_active=True).prefetch_related('services__features')
        return ctx

    def get(self, request, *args, **kwargs):
        return redirect('services:list')


class PortfolioView(TemplateView):
    template_name = 'core/portfolio.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['projects'] = Project.objects.filter(is_active=True).prefetch_related('technologies')
        return ctx

    def get(self, request, *args, **kwargs):
        return redirect('portfolio:list')


@method_decorator(cache_page(900), name='dispatch')
class BlogView(ListView):
    template_name = 'core/blog.html'
    context_object_name = 'posts'
    paginate_by = 9
    queryset = Post.objects.filter(is_published=True).select_related('category', 'author')

    def get(self, request, *args, **kwargs):
        return redirect('blog:list')


class CareersView(TemplateView):
    template_name = 'core/careers.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['jobs'] = JobOpening.objects.filter(is_active=True)
        return ctx

    def get(self, request, *args, **kwargs):
        return redirect('careers:list')





from django.http import HttpResponse
from django.shortcuts import render


def robots_txt(request):
    lines = [
        'User-agent: *',
        'Disallow: /admin/',
        'Disallow: /dashboard/',
        'Disallow: /accounts/',
        'Disallow: /ckeditor/',
        'Allow: /',
        '',
        'Sitemap: ' + request.build_absolute_uri('/sitemap.xml'),
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


def rate_limited(request, exception=None):
    return render(request, 'core/429.html', status=429)


@method_decorator(cache_page(900), name='dispatch')
class FAQView(TemplateView):
    template_name = 'core/faq.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['faq_categories'] = FAQCategory.objects.filter(is_active=True).prefetch_related('faqs')
        ctx['uncategorized_faqs'] = FAQ.objects.filter(is_published=True, category__isnull=True).select_related('category')
        return ctx
