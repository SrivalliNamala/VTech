from django.contrib import admin
from django.utils.html import format_html, mark_safe
from django.utils.translation import gettext_lazy as _

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'company', 'subject_colored', 'is_read_status', 'is_spam_badge', 'ip_address', 'created_at')
    list_filter = ('subject', 'is_read', 'is_spam', 'created_at')
    search_fields = ('name', 'email', 'company', 'message', 'subject')
    readonly_fields = ('created_at', 'ip_address', 'user_agent')
    date_hierarchy = 'created_at'
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('name', 'email', 'phone', 'company', 'subject', 'message')}),
        (_('Status'), {'fields': ('is_read', 'replied_at')}),
        (_('Spam Protection'), {'fields': ('is_spam', 'ip_address', 'user_agent', 'submitted_at'), 'classes': ('collapse',)}),
        (_('Timestamps'), {'fields': ('created_at',)}),
    )

    def subject_colored(self, obj):
        colors = {
            'general': '#6b7280',
            'project': '#3b82f6',
            'support': '#f59e0b',
            'partnership': '#8b5cf6',
            'other': '#6b7280',
        }
        return format_html('<span style="color:{}; font-weight:600;">{}</span>', colors.get(obj.subject, '#666'), obj.get_subject_display())
    subject_colored.short_description = _("Subject")

    def is_read_status(self, obj):
        if obj.is_read:
            return mark_safe('<span style="color:#10b981;">✓ Read</span>')
        return mark_safe('<span style="color:#ef4444; font-weight:600;">● Unread</span>')
    is_read_status.short_description = _("Status")

    def is_spam_badge(self, obj):
        if obj.is_spam:
            return mark_safe('<span style="color:#ef4444; font-weight:600;">SPAM</span>')
        return mark_safe('<span style="color:#10b981;">Clean</span>')
    is_spam_badge.short_description = _("Spam")

    actions = ['mark_as_read', 'mark_as_unread', 'mark_as_spam', 'mark_as_clean']

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = _("Mark selected as read")

    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
    mark_as_unread.short_description = _("Mark selected as unread")

    def mark_as_spam(self, request, queryset):
        queryset.update(is_spam=True)
    mark_as_spam.short_description = _("Mark selected as spam")

    def mark_as_clean(self, request, queryset):
        queryset.update(is_spam=False)
    mark_as_clean.short_description = _("Mark selected as clean")
