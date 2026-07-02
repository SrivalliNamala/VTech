from django.db import models
from django.utils.translation import gettext_lazy as _


class Testimonial(models.Model):
    client_name = models.CharField(_("client name"), max_length=255)
    company = models.CharField(_("company"), max_length=255, blank=True)
    designation = models.CharField(_("designation"), max_length=255, blank=True)
    photo = models.ImageField(_("photo"), upload_to="testimonials/", blank=True)
    content = models.TextField(_("testimonial"))
    rating = models.PositiveSmallIntegerField(_("rating"), default=5, help_text=_("Rating from 1 to 5"))
    is_approved = models.BooleanField(_("approved"), default=False, db_index=True)
    display_on_homepage = models.BooleanField(_("display on homepage"), default=False, db_index=True)
    order = models.PositiveIntegerField(_("order"), default=0)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("testimonial")
        verbose_name_plural = _("testimonials")
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.client_name} - {self.company or 'No Company'}"
