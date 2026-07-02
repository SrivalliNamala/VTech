from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html, mark_safe
from django.utils.translation import gettext_lazy as _

from .models import CustomUser, Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = _("Profile")
    fields = ('company', 'designation', 'address', 'city', 'country', 'website', 'linkedin_url', 'github_url', 'twitter_url')


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ('email', 'full_name', 'thumbnail_preview', 'is_staff', 'is_active', 'is_approved', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'is_approved', 'date_joined')
    search_fields = ('email', 'full_name', 'phone')
    ordering = ('-date_joined',)
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('full_name', 'phone', 'profile_picture', 'bio')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_approved', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'password1', 'password2'),
        }),
    )

    readonly_fields = ('date_joined', 'last_login', 'updated_at')
    inlines = [ProfileInline]

    def thumbnail_preview(self, obj):
        if obj.profile_picture:
            return format_html('<img src="{}" width="40" height="40" style="border-radius:50%; object-fit:cover;" />', obj.profile_picture.url)
        return mark_safe('<span style="color:#999;">No photo</span>')
    thumbnail_preview.short_description = _("Photo")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'designation', 'city', 'country')
    search_fields = ('user__email', 'user__full_name', 'company', 'designation')
    list_filter = ('country', 'city')
    list_per_page = 25
