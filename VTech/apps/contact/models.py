from django.db import models
from django.utils.translation import gettext_lazy as _


class Inquiry(models.Model):
    class Subject(models.TextChoices):
        GENERAL = "general", _("General Inquiry")
        PROJECT = "project", _("Project Discussion")
        SUPPORT = "support", _("Technical Support")
        PARTNERSHIP = "partnership", _("Partnership")
        OTHER = "other", _("Other")

    name = models.CharField(_("name"), max_length=255)
    email = models.EmailField(_("email"))
    phone = models.CharField(_("phone"), max_length=20, blank=True)
    company = models.CharField(_("company"), max_length=255, blank=True)
    subject = models.CharField(_("subject"), max_length=50, choices=Subject.choices, default=Subject.GENERAL, db_index=True)
    message = models.TextField(_("message"))
    is_read = models.BooleanField(_("read"), default=False, db_index=True)
    replied_at = models.DateTimeField(_("replied at"), null=True, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    # Spam protection
    ip_address = models.GenericIPAddressField(_("IP address"), blank=True, null=True)
    user_agent = models.TextField(_("user agent"), blank=True)
    submitted_at = models.DateTimeField(_("submitted at"), blank=True, null=True)
    is_spam = models.BooleanField(_("spam"), default=False, db_index=True)

    class Meta:
        verbose_name = _("inquiry")
        verbose_name_plural = _("inquiries")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.get_subject_display()}"
