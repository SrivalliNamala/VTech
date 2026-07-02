from django.contrib import admin
from django.utils.html import format_html
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from .models import ServiceCategory, Service, ServiceFeature


class ServiceFeatureInline(admin.TabularInline):
    model = ServiceFeature
    extra = 1
    fields = ('title', 'description', 'icon', 'order')
    ordering = ('order',)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon_display', 'order', 'is_active', 'service_count')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25

    def icon_display(self, obj):
        if obj.icon:
            return format_html('<i class="{}"></i>', obj.icon)
        return "-"
    icon_display.short_description = _("Icon")

    def service_count(self, obj):
        return obj.services.count()
    service_count.short_description = _("Services")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'thumbnail_preview', 'is_featured', 'order', 'is_active')
    list_filter = ('category', 'is_featured', 'is_active')
    search_fields = ('title', 'short_description', 'description')
    list_editable = ('order', 'is_featured', 'is_active')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ServiceFeatureInline]
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('category', 'title', 'slug', 'short_description', 'description', 'icon', 'image')}),
        (_('SEO'), {'fields': ('seo_title', 'seo_description'), 'classes': ('collapse',)}),
        (_('Settings'), {'fields': ('is_featured', 'order', 'is_active')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )

    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" height="40" style="object-fit:cover;" />', obj.image.url)
        return "-"
    thumbnail_preview.short_description = _("Image")
