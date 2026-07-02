from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import SiteSetting, ContactInfo, NewsletterSubscriber


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'tagline', 'logo_preview', 'email', 'phone', 'updated_at')
    search_fields = ('site_name', 'tagline', 'email')
    readonly_fields = ('created_at', 'updated_at')

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" height="40" />', obj.logo.url)
        return "-"
    logo_preview.short_description = _("Logo")

    def has_add_permission(self, request):
        if SiteSetting.objects.count() > 0:
            return False
        return super().has_add_permission(request)


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    list_display = ('label', 'phone', 'email', 'is_primary', 'order')
    list_filter = ('is_primary',)
    search_fields = ('label', 'phone', 'email', 'address')
    list_editable = ('order', 'is_primary')
    list_per_page = 25


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'subscribed_at')
    list_filter = ('is_active', 'subscribed_at')
    search_fields = ('email',)
    readonly_fields = ('subscribed_at', 'unsubscribed_at')
    list_per_page = 25
