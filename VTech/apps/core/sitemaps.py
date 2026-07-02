from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.blog.models import Post
from apps.careers.models import JobOpening
from apps.faq.models import FAQ
from apps.portfolio.models import Project
from apps.services.models import Service, ServiceCategory
from apps.testimonials.models import Testimonial


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        return ['core:home', 'core:about', 'core:faq', 'contact:contact', 'testimonials:list', 'careers:list']

    def location(self, item):
        return reverse(item)


class BlogPostSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return Post.objects.filter(is_published=True).select_related('author')

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('blog:detail', kwargs={'slug': obj.slug})


class ServiceSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return Service.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('services:detail', kwargs={'slug': obj.slug})


class ProjectSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        return Project.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('portfolio:detail', kwargs={'slug': obj.slug})


class JobOpeningSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return JobOpening.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('careers:detail', kwargs={'slug': obj.slug})


class FAQSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.4

    def items(self):
        return FAQ.objects.filter(is_published=True)


class TestimonialSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.4

    def items(self):
        return Testimonial.objects.filter(is_approved=True)


class ServiceCategorySitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        return ServiceCategory.objects.filter(is_active=True)

    def location(self, obj):
        return reverse('services:list') + f'?category={obj.slug}'


sitemaps = {
    'static': StaticViewSitemap,
    'blog': BlogPostSitemap,
    'services': ServiceSitemap,
    'projects': ProjectSitemap,
    'jobs': JobOpeningSitemap,
    'faqs': FAQSitemap,
    'testimonials': TestimonialSitemap,
    'categories': ServiceCategorySitemap,
}
