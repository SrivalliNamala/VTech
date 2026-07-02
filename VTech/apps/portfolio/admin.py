from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Technology, Project, ProjectGallery


class ProjectGalleryInline(admin.TabularInline):
    model = ProjectGallery
    extra = 1
    fields = ('image', 'alt_text', 'thumbnail_preview', 'is_featured', 'order')
    readonly_fields = ('thumbnail_preview',)
    ordering = ('order',)

    def thumbnail_preview(self, obj):
        if obj.pk and obj.image:
            return format_html('<img src="{}" width="80" height="60" style="object-fit:cover;" />', obj.image.url)
        return "-"
    thumbnail_preview.short_description = _("Preview")


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ('name', 'logo_preview', 'website_link', 'is_active')
    search_fields = ('name',)
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}
    list_per_page = 25

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" height="30" />', obj.logo.url)
        return "-"
    logo_preview.short_description = _("Logo")

    def website_link(self, obj):
        if obj.website:
            return format_html('<a href="{}" target="_blank">{}</a>', obj.website, obj.website)
        return "-"
    website_link.short_description = _("Website")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'client', 'thumbnail_preview', 'completion_date', 'is_featured', 'order', 'is_active')
    list_filter = ('is_featured', 'is_active', 'technologies', 'completion_date')
    search_fields = ('title', 'client', 'description', 'challenge', 'solution')
    list_editable = ('order', 'is_featured', 'is_active')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    filter_horizontal = ('technologies',)
    inlines = [ProjectGalleryInline]
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('title', 'slug', 'client', 'duration', 'thumbnail')}),
        (_('Description'), {'fields': ('description', 'challenge', 'solution', 'results')}),
        (_('Links'), {'fields': ('live_url', 'github_url')}),
        (_('Technologies'), {'fields': ('technologies',), 'classes': ('collapse',)}),
        (_('SEO'), {'fields': ('seo_title', 'seo_description'), 'classes': ('collapse',)}),
        (_('Settings'), {'fields': ('is_featured', 'is_active', 'order', 'completion_date')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html('<img src="{}" width="80" height="50" style="object-fit:cover;" />', obj.thumbnail.url)
        return "-"
    thumbnail_preview.short_description = _("Thumbnail")
