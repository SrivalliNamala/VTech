from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.blog.models import BlogCategory, Comment, Post, Tag

User = get_user_model()


class BlogListViewTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name='Tech')
        self.author = User.objects.create_user(email='author@example.com', password='test')
        self.post = Post.objects.create(
            category=self.category,
            author=self.author,
            title='Published Post',
            content='Content',
            is_published=True,
        )
        self.draft = Post.objects.create(
            author=self.author,
            title='Draft Post',
            is_published=False,
        )

    def test_blog_list_loads(self):
        response = self.client.get(reverse('blog:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/blog_list.html')

    def test_blog_list_shows_published_only(self):
        response = self.client.get(reverse('blog:list'))
        self.assertContains(response, 'Published Post')
        self.assertNotContains(response, 'Draft Post')

    def test_blog_list_filter_by_category(self):
        response = self.client.get(reverse('blog:list'), {'category': self.category.slug})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Published Post')

    def test_blog_list_has_context(self):
        response = self.client.get(reverse('blog:list'))
        self.assertIn('categories', response.context)
        self.assertIn('tags', response.context)
        self.assertIn('recent_posts', response.context)
        self.assertIn('popular_posts', response.context)


class BlogDetailViewTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name='Tech')
        self.author = User.objects.create_user(email='author@example.com', password='test')
        self.post = Post.objects.create(
            category=self.category,
            author=self.author,
            title='Detail Post',
            content='Content here',
            is_published=True,
        )

    def test_blog_detail_loads(self):
        response = self.client.get(
            reverse('blog:detail', kwargs={'slug': self.post.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/blog_detail.html')

    def test_blog_detail_404_for_draft(self):
        self.post.is_published = False
        self.post.save()
        response = self.client.get(
            reverse('blog:detail', kwargs={'slug': self.post.slug})
        )
        self.assertEqual(response.status_code, 404)

    def test_blog_detail_increments_views(self):
        old_views = self.post.views
        self.client.get(reverse('blog:detail', kwargs={'slug': self.post.slug}))
        self.post.refresh_from_db()
        self.assertEqual(self.post.views, old_views + 1)

    def test_blog_detail_context(self):
        response = self.client.get(
            reverse('blog:detail', kwargs={'slug': self.post.slug})
        )
        self.assertIn('post', response.context)
        self.assertIn('comments', response.context)
        self.assertIn('comment_form', response.context)
        self.assertIn('related_posts', response.context)

    def test_comment_submission(self):
        response = self.client.post(
            reverse('blog:detail', kwargs={'slug': self.post.slug}),
            {
                'name': 'Commenter',
                'email': 'comment@example.com',
                'body': 'Nice post!',
            }
        )
        self.assertRedirects(
            response, reverse('blog:detail', kwargs={'slug': self.post.slug})
        )
        self.assertEqual(Comment.objects.filter(post=self.post).count(), 1)
