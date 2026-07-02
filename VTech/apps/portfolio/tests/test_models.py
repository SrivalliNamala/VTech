from django.test import TestCase

from apps.portfolio.models import Project, ProjectGallery, Technology


class TechnologyModelTests(TestCase):
    def test_create_technology(self):
        tech = Technology.objects.create(name='Python')
        self.assertEqual(str(tech), 'Python')
        self.assertEqual(tech.slug, 'python')
        self.assertTrue(tech.is_active)

    def test_slug_auto_generated(self):
        tech = Technology.objects.create(name='React.js')
        self.assertEqual(tech.slug, 'reactjs')

    def test_unique_name(self):
        Technology.objects.create(name='Django')
        with self.assertRaises(Exception):
            Technology.objects.create(name='Django')


class ProjectModelTests(TestCase):
    def setUp(self):
        self.tech = Technology.objects.create(name='Python')

    def test_create_project(self):
        project = Project.objects.create(
            title='E-commerce Platform',
            client='Acme Corp',
            duration='3 months',
        )
        self.assertEqual(str(project), 'E-commerce Platform')
        self.assertEqual(project.slug, 'e-commerce-platform')
        self.assertTrue(project.is_active)
        self.assertFalse(project.is_featured)

    def test_slug_auto_generated(self):
        project = Project.objects.create(title='My Project')
        self.assertEqual(project.slug, 'my-project')

    def test_technologies_m2m(self):
        project = Project.objects.create(title='Tech Project')
        project.technologies.add(self.tech)
        self.assertIn(self.tech, project.technologies.all())

    def test_ordering(self):
        from datetime import date
        p1 = Project.objects.create(title='A', completion_date=date(2024, 1, 1))
        p2 = Project.objects.create(title='B', order=1)
        qs = Project.objects.all()
        self.assertEqual(qs[0], p1)
        self.assertEqual(qs[1], p2)


class ProjectGalleryModelTests(TestCase):
    def setUp(self):
        self.project = Project.objects.create(title='Gallery Project')

    def test_create_gallery_image(self):
        gallery = ProjectGallery.objects.create(
            project=self.project,
            alt_text='Screenshot',
        )
        self.assertEqual(str(gallery), 'Gallery Project - Screenshot')
        self.assertFalse(gallery.is_featured)
