from django.contrib import admin

admin.site.site_header = "VTech Administration"
admin.site.site_title = "VTech Admin"
admin.site.index_title = "Dashboard"
admin.site.site_url = "/"


def get_dashboard_stats(request):
    from apps.accounts.models import CustomUser
    from apps.services.models import Service
    from apps.portfolio.models import Project
    from apps.blog.models import Post
    from apps.contact.models import Inquiry
    from apps.careers.models import JobApplication
    from apps.testimonials.models import Testimonial

    return {
        'stats': {
            'users': CustomUser.objects.count(),
            'services': Service.objects.filter(is_active=True).count(),
            'projects': Project.objects.filter(is_active=True).count(),
            'posts': Post.objects.filter(is_published=True).count(),
            'inquiries': Inquiry.objects.filter(is_read=False).count(),
            'applications': JobApplication.objects.filter(status='pending').count(),
            'testimonials': Testimonial.objects.filter(is_approved=False).count(),
        },
        'recent_inquiries': Inquiry.objects.order_by('-created_at')[:5],
        'recent_applications': JobApplication.objects.order_by('-applied_at')[:5],
    }
