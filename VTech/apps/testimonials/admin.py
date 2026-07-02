from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'company', 'designation', 'photo_preview', 'rating_stars', 'is_approved', 'display_on_homepage', 'order')
    list_filter = ('is_approved', 'display_on_homepage', 'rating')
    search_fields = ('client_name', 'company', 'content')
    list_editable = ('is_approved', 'display_on_homepage', 'order')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('client_name', 'company', 'designation', 'photo', 'content', 'rating')}),
        (_('Settings'), {'fields': ('is_approved', 'display_on_homepage', 'order')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )

    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:50%; object-fit:cover;" />', obj.photo.url)
        return "-"
    photo_preview.short_description = _("Photo")

    def rating_stars(self, obj):
        stars = "★" * obj.rating + "☆" * (5 - obj.rating)
        return format_html('<span style="color:#f59e0b;">{}</span>', stars)
    rating_stars.short_description = _("Rating")
