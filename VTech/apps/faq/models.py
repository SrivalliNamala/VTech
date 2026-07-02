from django.db import models
from django.utils.translation import gettext_lazy as _
from ckeditor.fields import RichTextField


class FAQCategory(models.Model):
    name = models.CharField(_("name"), max_length=255, unique=True)
    order = models.PositiveIntegerField(_("order"), default=0)
    is_active = models.BooleanField(_("active"), default=True, db_index=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("FAQ category")
        verbose_name_plural = _("FAQ categories")
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class FAQ(models.Model):
    category = models.ForeignKey(
        FAQCategory, on_delete=models.CASCADE, related_name="faqs", verbose_name=_("category"), blank=True, null=True
    )
    question = models.CharField(_("question"), max_length=500)
    answer = RichTextField(_("answer"), config_name='default')
    is_published = models.BooleanField(_("published"), default=True, db_index=True)
    order = models.PositiveIntegerField(_("order"), default=0)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("FAQ")
        verbose_name_plural = _("FAQs")
        ordering = ["order", "question"]

    def __str__(self):
        return self.question
