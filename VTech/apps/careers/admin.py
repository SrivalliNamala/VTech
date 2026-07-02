from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import JobOpening, JobApplication
from .utils import send_application_status_update


@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'location', 'job_type', 'experience_level', 'vacancies', 'is_active', 'closing_date', 'application_count')
    list_filter = ('job_type', 'experience_level', 'is_active', 'department')
    search_fields = ('title', 'department', 'location', 'description')
    list_editable = ('is_active',)
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('posted_at', 'created_at', 'updated_at')
    date_hierarchy = 'posted_at'
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('title', 'slug', 'department', 'location', 'job_type', 'experience_level')}),
        (_('Details'), {'fields': ('description', 'requirements', 'responsibilities', 'salary_range', 'vacancies')}),
        (_('SEO'), {'fields': ('seo_title', 'seo_description'), 'classes': ('collapse',)}),
        (_('Settings'), {'fields': ('is_active', 'closing_date')}),
        (_('Timestamps'), {'fields': ('posted_at', 'created_at', 'updated_at')}),
    )

    def application_count(self, obj):
        count = obj.applications.count()
        return format_html('<a href="{}?job__id__exact={}">{}</a>', '/admin/careers/jobapplication/', obj.id, count)
    application_count.short_description = _("Applications")


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'job', 'status_colored', 'resume_link', 'applied_at', 'reviewed_at')
    list_filter = ('status', 'job', 'applied_at')
    search_fields = ('full_name', 'email', 'phone', 'job__title')
    readonly_fields = ('applied_at',)
    date_hierarchy = 'applied_at'
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('job', 'full_name', 'email', 'phone', 'resume', 'cover_letter')}),
        (_('Links'), {'fields': ('portfolio_url', 'linkedin_url')}),
        (_('Review'), {'fields': ('status', 'notes', 'reviewed_at')}),
        (_('Timestamps'), {'fields': ('applied_at',)}),
    )

    def status_colored(self, obj):
        colors = {
            'pending': '#f59e0b',
            'reviewed': '#3b82f6',
            'shortlisted': '#8b5cf6',
            'interviewed': '#06b6d4',
            'rejected': '#ef4444',
            'hired': '#10b981',
        }
        return format_html('<span style="color:{}; font-weight:600;">{}</span>', colors.get(obj.status, '#666'), obj.get_status_display())
    status_colored.short_description = _("Status")

    def resume_link(self, obj):
        if obj.resume:
            return format_html('<a href="{}" target="_blank">📄 View</a>', obj.resume.url)
        return "-"
    resume_link.short_description = _("Resume")

    actions = ['mark_reviewed', 'mark_shortlisted', 'mark_interviewed', 'mark_hired', 'mark_rejected']

    def save_model(self, request, obj, form, change):
        if 'status' in form.changed_data and obj.status != 'pending' and not obj.reviewed_at:
            from django.utils import timezone
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
        if change and 'status' in form.changed_data:
            try:
                send_application_status_update(obj)
            except Exception:
                pass

    def _bulk_status_update(self, request, queryset, status, label):
        from django.utils import timezone
        updated = queryset.update(status=status, reviewed_at=timezone.now())
        for app in queryset:
            try:
                send_application_status_update(app)
            except Exception:
                pass
        self.message_user(request, _("%(count)d application(s) marked as %(label)s.") % {'count': updated, 'label': label})

    def mark_reviewed(self, request, queryset):
        self._bulk_status_update(request, queryset, 'reviewed', 'Reviewed')
    mark_reviewed.short_description = _("Mark selected as Reviewed")

    def mark_shortlisted(self, request, queryset):
        self._bulk_status_update(request, queryset, 'shortlisted', 'Shortlisted')
    mark_shortlisted.short_description = _("Mark selected as Shortlisted")

    def mark_interviewed(self, request, queryset):
        self._bulk_status_update(request, queryset, 'interviewed', 'Interviewed')
    mark_interviewed.short_description = _("Mark selected as Interviewed")

    def mark_hired(self, request, queryset):
        self._bulk_status_update(request, queryset, 'hired', 'Hired')
    mark_hired.short_description = _("Mark selected as Hired")

    def mark_rejected(self, request, queryset):
        self._bulk_status_update(request, queryset, 'rejected', 'Rejected')
    mark_rejected.short_description = _("Mark selected as Rejected")
