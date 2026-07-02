from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from apps.careers.forms import JobApplicationForm


class JobApplicationFormTests(TestCase):
    def test_valid_form(self):
        data = {
            'full_name': 'John Doe',
            'email': 'john@example.com',
            'phone': '+1234567890',
        }
        form = JobApplicationForm(data)
        self.assertTrue(form.is_valid())

    def test_blank_name_invalid(self):
        data = {'full_name': '', 'email': 'john@example.com'}
        form = JobApplicationForm(data)
        self.assertFalse(form.is_valid())

    def test_invalid_email(self):
        data = {'full_name': 'John', 'email': 'not-email'}
        form = JobApplicationForm(data)
        self.assertFalse(form.is_valid())

    def test_optional_fields(self):
        data = {
            'full_name': 'John',
            'email': 'john@example.com',
        }
        form = JobApplicationForm(data)
        self.assertTrue(form.is_valid())
        self.assertFalse(form.fields['phone'].required)
        self.assertFalse(form.fields['cover_letter'].required)
        self.assertFalse(form.fields['portfolio_url'].required)
        self.assertFalse(form.fields['linkedin_url'].required)

    def test_invalid_file_extension(self):
        data = {
            'full_name': 'John',
            'email': 'john@example.com',
        }
        f = SimpleUploadedFile('resume.exe', b'some content', content_type='application/octet-stream')
        form = JobApplicationForm(data, files={'resume': f})
        self.assertFalse(form.is_valid())
        self.assertIn('Only PDF and DOC/DOCX files are allowed', str(form.errors))
