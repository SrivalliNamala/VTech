from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.blog.models import BlogCategory, Comment, Post, Tag

User = get_user_model()


class BlogCategoryModelTests(TestCase):
    def test_create_category(self):
        cat = BlogCategory.objects.create(name='Technology')
        self.assertEqual(str(cat), 'Technology')
        self.assertEqual(cat.slug, 'technology')
        self.assertTrue(cat.is_active)

    def test_unique_name(self):
        BlogCategory.objects.create(name='Tech')
        with self.assertRaises(Exception):
            BlogCategory.objects.create(name='Tech')


class TagModelTests(TestCase):
    def test_create_tag(self):
        tag = Tag.objects.create(name='Django')
        self.assertEqual(str(tag), 'Django')
        self.assertEqual(tag.slug, 'django')

    def test_unique_name(self):
        Tag.objects.create(name='Python')
        with self.assertRaises(Exception):
            Tag.objects.create(name='Python')


class PostModelTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name='Tech')
        self.author = User.objects.create_user(email='author@example.com', password='test')

    def test_create_post(self):
        post = Post.objects.create(
            category=self.category,
            author=self.author,
            title='Test Post',
            content='Content here',
            is_published=True,
        )
        self.assertEqual(str(post), 'Test Post')
        self.assertEqual(post.slug, 'test-post')
        self.assertTrue(post.is_published)

    def test_slug_auto_generated(self):
        post = Post.objects.create(title='Another Post', author=self.author)
        self.assertEqual(post.slug, 'another-post')

    def test_default_reading_time(self):
        post = Post.objects.create(title='Fast Read', author=self.author)
        self.assertEqual(post.reading_time, 1)

    def test_default_views(self):
        post = Post.objects.create(title='No Views', author=self.author)
        self.assertEqual(post.views, 0)


class CommentModelTests(TestCase):
    def setUp(self):
        author = User.objects.create_user(email='author@example.com', password='test')
        self.post = Post.objects.create(title='Post with Comments', author=author)

    def test_create_comment(self):
        comment = Comment.objects.create(
            post=self.post,
            name='John Doe',
            email='john@example.com',
            body='Great post!',
        )
        self.assertEqual(str(comment), f'Comment by John Doe on {self.post.title}')
        self.assertFalse(comment.is_approved)

    def test_comment_approval_default(self):
        comment = Comment.objects.create(
            post=self.post,
            name='Jane',
            email='jane@example.com',
            body='Nice!',
        )
        self.assertFalse(comment.is_approved)
