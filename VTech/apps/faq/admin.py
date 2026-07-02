from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import FAQCategory, FAQ


class FAQInline(admin.TabularInline):
    model = FAQ
    extra = 1
    fields = ('question', 'is_published', 'order')
    ordering = ('order',)


@admin.register(FAQCategory)
class FAQCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active', 'faq_count')
    list_filter = ('is_active',)
    search_fields = ('name',)
    list_editable = ('order', 'is_active')
    inlines = [FAQInline]
    list_per_page = 25

    def faq_count(self, obj):
        return obj.faqs.count()
    faq_count.short_description = _("FAQs")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'is_published', 'order')
    list_filter = ('is_published', 'category')
    search_fields = ('question', 'answer')
    list_editable = ('is_published', 'order')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('category', 'question', 'answer')}),
        (_('Settings'), {'fields': ('is_published', 'order')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )
