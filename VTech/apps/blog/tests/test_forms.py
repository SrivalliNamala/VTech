from django.test import TestCase

from apps.blog.forms import CommentForm


class CommentFormTests(TestCase):
    def test_valid_form(self):
        data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'body': 'Great article!',
        }
        form = CommentForm(data)
        self.assertTrue(form.is_valid())

    def test_blank_name_invalid(self):
        data = {
            'name': '',
            'email': 'john@example.com',
            'body': 'Great article!',
        }
        form = CommentForm(data)
        self.assertFalse(form.is_valid())

    def test_blank_email_invalid(self):
        data = {
            'name': 'John',
            'email': '',
            'body': 'Test',
        }
        form = CommentForm(data)
        self.assertFalse(form.is_valid())

    def test_blank_body_invalid(self):
        data = {
            'name': 'John',
            'email': 'john@example.com',
            'body': '',
        }
        form = CommentForm(data)
        self.assertFalse(form.is_valid())

    def test_website_optional(self):
        data = {
            'name': 'John',
            'email': 'john@example.com',
            'body': 'Test',
            'website': '',
        }
        form = CommentForm(data)
        self.assertTrue(form.is_valid())

    def test_invalid_email(self):
        data = {
            'name': 'John',
            'email': 'not-an-email',
            'body': 'Test',
        }
        form = CommentForm(data)
        self.assertFalse(form.is_valid())
