from django.contrib import messages
from django.db.models import Count, F, Q
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import DetailView, ListView

from apps.core.seo import SEOMixin
from .forms import CommentForm
from .models import BlogCategory, Comment, Post, Tag


@method_decorator(cache_page(900), name='dispatch')
class BlogListView(ListView):
    model = Post
    template_name = 'blog/blog_list.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        qs = Post.objects.filter(is_published=True).select_related('category', 'author').prefetch_related('tags')

        category_slug = self.request.GET.get('category')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        tag_slug = self.request.GET.get('tag')
        if tag_slug:
            qs = qs.filter(tags__slug=tag_slug)

        query = self.request.GET.get('q', '').strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query) |
                Q(excerpt__icontains=query) |
                Q(content__icontains=query) |
                Q(category__name__icontains=query) |
                Q(tags__name__icontains=query)
            ).distinct()

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = BlogCategory.objects.filter(is_active=True).annotate(post_count=Count('posts'))
        ctx['tags'] = Tag.objects.annotate(post_count=Count('posts')).filter(post_count__gt=0)
        ctx['recent_posts'] = Post.objects.filter(is_published=True).select_related('category', 'author')[:4]
        ctx['popular_posts'] = Post.objects.filter(is_published=True).select_related('category', 'author').order_by('-views')[:4]
        ctx['current_category'] = self.request.GET.get('category', '')
        ctx['current_tag'] = self.request.GET.get('tag', '')
        ctx['current_query'] = self.request.GET.get('q', '')
        return ctx


@method_decorator(cache_page(900), name='get')
class BlogDetailView(SEOMixin, DetailView):
    model = Post
    template_name = 'blog/blog_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return Post.objects.filter(is_published=True).select_related('category', 'author').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        post = self.get_object()

        Post.objects.filter(pk=post.pk).update(views=F('views') + 1)
        post.refresh_from_db()

        ctx['is_article'] = True
        ctx['meta_image'] = ''
        if post.featured_image:
            ctx['meta_image'] = self.request.build_absolute_uri(post.featured_image.url)

        ctx['comments'] = Comment.objects.filter(post=post, is_approved=True)
        ctx['comment_form'] = CommentForm()
        ctx['related_posts'] = Post.objects.filter(
            is_published=True
        ).filter(
            Q(category=post.category) | Q(tags__in=post.tags.all())
        ).exclude(id=post.id).select_related('category', 'author').distinct()[:3]
        ctx['categories'] = BlogCategory.objects.filter(is_active=True).annotate(post_count=Count('posts'))
        ctx['tags'] = Tag.objects.annotate(post_count=Count('posts')).filter(post_count__gt=0)
        ctx['recent_posts'] = Post.objects.filter(is_published=True).exclude(id=post.id).select_related('category', 'author')[:4]
        ctx['popular_posts'] = Post.objects.filter(is_published=True).select_related('category', 'author').order_by('-views').exclude(id=post.id)[:4]
        return ctx

    def post(self, request, *args, **kwargs):
        post = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            messages.success(request, 'Thank you for your comment! It will be displayed after moderation.')
        else:
            messages.error(request, 'Please correct the errors below.')
        return redirect('blog:detail', slug=post.slug)



