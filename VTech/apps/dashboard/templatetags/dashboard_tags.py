from django import template

from apps.accounts.models import CustomUser
from apps.services.models import Service
from apps.portfolio.models import Project
from apps.blog.models import Post
from apps.contact.models import Inquiry
from apps.careers.models import JobApplication
from apps.testimonials.models import Testimonial

register = template.Library()


@register.simple_tag
def get_admin_stats():
    return {
        'users': CustomUser.objects.count(),
        'services': Service.objects.filter(is_active=True).count(),
        'projects': Project.objects.filter(is_active=True).count(),
        'posts': Post.objects.filter(is_published=True).count(),
        'inquiries': Inquiry.objects.filter(is_read=False).count(),
        'applications': JobApplication.objects.filter(status='pending').count(),
        'testimonials': Testimonial.objects.filter(is_approved=False).count(),
    }


@register.simple_tag
def get_recent_inquiries():
    return Inquiry.objects.order_by('-created_at')[:5]


@register.simple_tag
def get_recent_applications():
    return JobApplication.objects.order_by('-applied_at')[:5]


@register.simple_tag
def get_recent_posts():
    return Post.objects.order_by('-created_at')[:5]
