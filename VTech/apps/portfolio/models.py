from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from ckeditor.fields import RichTextField


class Technology(models.Model):
    name = models.CharField(_("name"), max_length=100, unique=True)
    slug = models.SlugField(_("slug"), max_length=100, unique=True, blank=True)
    logo = models.ImageField(_("logo"), upload_to="portfolio/technologies/", blank=True)
    website = models.URLField(_("website"), blank=True)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("technology")
        verbose_name_plural = _("technologies")
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(_("title"), max_length=255)
    slug = models.SlugField(_("slug"), max_length=255, unique=True, blank=True)
    client = models.CharField(_("client"), max_length=255, blank=True)
    duration = models.CharField(_("duration"), max_length=100, blank=True, help_text=_("e.g. 3 months"))
    description = RichTextField(_("description"), blank=True, config_name='default')
    challenge = RichTextField(_("challenge"), blank=True, config_name='default')
    solution = RichTextField(_("solution"), blank=True, config_name='default')
    results = RichTextField(_("results"), blank=True, config_name='default')
    technologies = models.ManyToManyField(
        Technology, related_name="projects", verbose_name=_("technologies"), blank=True
    )
    thumbnail = models.ImageField(_("thumbnail"), upload_to="portfolio/thumbnails/", blank=True)
    live_url = models.URLField(_("live URL"), blank=True)
    github_url = models.URLField(_("GitHub URL"), blank=True)
    is_featured = models.BooleanField(_("featured"), default=False, db_index=True)
    completion_date = models.DateField(_("completion date"), null=True, blank=True, db_index=True)
    order = models.PositiveIntegerField(_("order"), default=0)
    seo_title = models.CharField(_("SEO title"), max_length=120, blank=True)
    seo_description = models.CharField(_("SEO description"), max_length=320, blank=True)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("project")
        verbose_name_plural = _("projects")
        ordering = ["order", "-completion_date"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ProjectGallery(models.Model):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="gallery", verbose_name=_("project")
    )
    image = models.ImageField(_("image"), upload_to="portfolio/gallery/")
    alt_text = models.CharField(_("alt text"), max_length=255, blank=True)
    is_featured = models.BooleanField(_("featured"), default=False)
    order = models.PositiveIntegerField(_("order"), default=0)

    class Meta:
        verbose_name = _("gallery image")
        verbose_name_plural = _("gallery images")
        ordering = ["order"]

    def __str__(self):
        return f"{self.project.title} - {self.alt_text or 'Image'}"
