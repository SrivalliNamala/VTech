from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import BlogCategory, Tag, Post, Comment


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ('name', 'email', 'body', 'is_approved', 'created_at')
    readonly_fields = ('name', 'email', 'body', 'created_at')
    can_delete = True
    ordering = ('-created_at',)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'post_count', 'is_active')
    search_fields = ('name', 'description')
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)
    list_per_page = 25

    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = _("Posts")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)
    list_per_page = 25

    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = _("Posts")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'thumbnail_preview', 'is_published', 'is_featured', 'views', 'reading_time', 'published_at')
    list_filter = ('is_published', 'is_featured', 'category', 'tags', 'published_at')
    search_fields = ('title', 'excerpt', 'content')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views', 'slug', 'created_at', 'updated_at')
    filter_horizontal = ('tags',)
    date_hierarchy = 'published_at'
    inlines = [CommentInline]
    list_per_page = 25

    fieldsets = (
        (None, {'fields': ('category', 'tags', 'author', 'title', 'slug', 'excerpt', 'content', 'featured_image')}),
        (_('SEO'), {'fields': ('seo_title', 'seo_description'), 'classes': ('collapse',)}),
        (_('Settings'), {'fields': ('is_published', 'is_featured', 'reading_time', 'published_at')}),
        (_('Metadata'), {'fields': ('views', 'created_at', 'updated_at')}),
    )

    def thumbnail_preview(self, obj):
        if obj.featured_image:
            return format_html('<img src="{}" width="80" height="50" style="object-fit:cover;" />', obj.featured_image.url)
        return "-"
    thumbnail_preview.short_description = _("Image")

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'post', 'truncated_body', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'body', 'post__title')
    list_editable = ('is_approved',)
    readonly_fields = ('created_at',)
    list_per_page = 25

    def truncated_body(self, obj):
        return obj.body[:75] + "..." if len(obj.body) > 75 else obj.body
    truncated_body.short_description = _("Comment")
