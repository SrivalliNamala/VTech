from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from ckeditor.fields import RichTextField


class JobOpening(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = "full_time", _("Full Time")
        PART_TIME = "part_time", _("Part Time")
        CONTRACT = "contract", _("Contract")
        FREELANCE = "freelance", _("Freelance")
        REMOTE = "remote", _("Remote")
        INTERNSHIP = "internship", _("Internship")

    class ExperienceLevel(models.TextChoices):
        ENTRY = "entry", _("Entry Level")
        MID = "mid", _("Mid Level")
        SENIOR = "senior", _("Senior Level")
        LEAD = "lead", _("Lead / Manager")

    title = models.CharField(_("title"), max_length=255)
    slug = models.SlugField(_("slug"), max_length=255, unique=True, blank=True)
    department = models.CharField(_("department"), max_length=255, blank=True)
    location = models.CharField(_("location"), max_length=255, blank=True)
    job_type = models.CharField(_("job type"), max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    experience_level = models.CharField(
        _("experience level"), max_length=20, choices=ExperienceLevel.choices, default=ExperienceLevel.MID
    )
    description = RichTextField(_("description"), blank=True, config_name='default')
    requirements = RichTextField(_("requirements"), blank=True, config_name='default')
    responsibilities = RichTextField(_("responsibilities"), blank=True, config_name='default')
    salary_range = models.CharField(_("salary range"), max_length=100, blank=True)
    vacancies = models.PositiveIntegerField(_("vacancies"), default=1)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    posted_at = models.DateTimeField(_("posted at"), auto_now_add=True)
    closing_date = models.DateField(_("closing date"), null=True, blank=True)
    seo_title = models.CharField(_("SEO title"), max_length=120, blank=True)
    seo_description = models.CharField(_("SEO description"), max_length=320, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("job opening")
        verbose_name_plural = _("job openings")
        ordering = ["-posted_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.location or 'Remote'}"


class JobApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        REVIEWED = "reviewed", _("Reviewed")
        SHORTLISTED = "shortlisted", _("Shortlisted")
        INTERVIEWED = "interviewed", _("Interviewed")
        REJECTED = "rejected", _("Rejected")
        HIRED = "hired", _("Hired")

    job = models.ForeignKey(JobOpening, on_delete=models.CASCADE, related_name="applications", verbose_name=_("job"))
    full_name = models.CharField(_("full name"), max_length=255)
    email = models.EmailField(_("email"))
    phone = models.CharField(_("phone"), max_length=20, blank=True)
    resume = models.FileField(_("resume"), upload_to="careers/resumes/", help_text=_("PDF or DOCX"))
    cover_letter = models.TextField(_("cover letter"), blank=True)
    portfolio_url = models.URLField(_("portfolio URL"), blank=True)
    linkedin_url = models.URLField(_("LinkedIn URL"), blank=True)
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    notes = models.TextField(_("admin notes"), blank=True)
    applied_at = models.DateTimeField(_("applied at"), auto_now_add=True)
    reviewed_at = models.DateTimeField(_("reviewed at"), null=True, blank=True)

    class Meta:
        verbose_name = _("job application")
        verbose_name_plural = _("job applications")
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.full_name} - {self.job.title} ({self.get_status_display()})"
