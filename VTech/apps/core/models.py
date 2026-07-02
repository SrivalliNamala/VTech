from django.db import models
from django.utils.translation import gettext_lazy as _


class SiteSetting(models.Model):
    site_name = models.CharField(_("site name"), max_length=255, default="VTech")
    tagline = models.CharField(_("tagline"), max_length=500, blank=True)
    description = models.TextField(_("description"), blank=True)
    logo = models.ImageField(_("logo"), upload_to="site/", blank=True)
    favicon = models.ImageField(_("favicon"), upload_to="site/", blank=True)
    email = models.EmailField(_("email"), blank=True)
    phone = models.CharField(_("phone"), max_length=20, blank=True)
    address = models.TextField(_("address"), blank=True)
    footer_text = models.TextField(_("footer text"), blank=True)
    copyright_text = models.CharField(_("copyright text"), max_length=255, blank=True)
    facebook_url = models.URLField(_("Facebook URL"), blank=True)
    twitter_url = models.URLField(_("Twitter URL"), blank=True)
    linkedin_url = models.URLField(_("LinkedIn URL"), blank=True)
    instagram_url = models.URLField(_("Instagram URL"), blank=True)
    youtube_url = models.URLField(_("YouTube URL"), blank=True)
    map_embed_url = models.URLField(_("Google Maps embed URL"), blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("site setting")
        verbose_name_plural = _("site settings")

    def __str__(self):
        return self.site_name


class ContactInfo(models.Model):
    label = models.CharField(_("label"), max_length=100, help_text=_("e.g. Head Office"))
    address = models.TextField(_("address"), blank=True)
    phone = models.CharField(_("phone"), max_length=20, blank=True)
    email = models.EmailField(_("email"), blank=True)
    working_hours = models.CharField(_("working hours"), max_length=255, blank=True)
    latitude = models.CharField(_("latitude"), max_length=50, blank=True)
    longitude = models.CharField(_("longitude"), max_length=50, blank=True)
    is_primary = models.BooleanField(_("primary"), default=False, db_index=True)
    order = models.PositiveIntegerField(_("order"), default=0)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("contact info")
        verbose_name_plural = _("contact info")
        ordering = ["order"]

    def __str__(self):
        return f"{self.label} - {self.phone or self.email}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(_("email"), unique=True)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    subscribed_at = models.DateTimeField(_("subscribed at"), auto_now_add=True)
    unsubscribed_at = models.DateTimeField(_("unsubscribed at"), null=True, blank=True)

    class Meta:
        verbose_name = _("newsletter subscriber")
        verbose_name_plural = _("newsletter subscribers")
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email
