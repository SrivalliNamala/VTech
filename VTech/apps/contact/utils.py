from django.conf import settings
from django.contrib.sites.models import Site
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.translation import gettext_lazy as _


def _get_site_url():
    try:
        site = Site.objects.get_current()
        return f"https://{site.domain}" if site.domain else ""
    except Exception:
        return ""


def _email_context(inquiry):
    return {
        'inquiry': inquiry,
        'site_url': _get_site_url(),
    }


def send_inquiry_notification(inquiry):
    subject = _("New Inquiry: %(subject)s from %(name)s") % {
        'subject': inquiry.get_subject_display(),
        'name': inquiry.name,
    }
    to_email = getattr(settings, 'CONTACT_NOTIFICATION_EMAIL', settings.DEFAULT_FROM_EMAIL)
    ctx = _email_context(inquiry)
    html = render_to_string('emails/contact/admin_notification.html', ctx)
    text = render_to_string('emails/contact/admin_notification.txt', ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [to_email])
    msg.attach_alternative(html, 'text/html')
    msg.send()


def send_inquiry_autoreply(inquiry):
    subject = _("Thank you for contacting VTech")
    ctx = _email_context(inquiry)
    html = render_to_string('emails/contact/auto_reply.html', ctx)
    text = render_to_string('emails/contact/auto_reply.txt', ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [inquiry.email])
    msg.attach_alternative(html, 'text/html')
    msg.send()
