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


def _email_context(application):
    return {
        'application': application,
        'job': application.job,
        'site_url': _get_site_url(),
    }


def send_application_notification(application):
    subject = _("New Job Application: %(name)s for %(job)s") % {
        'name': application.full_name,
        'job': application.job.title,
    }
    to_email = getattr(settings, 'CONTACT_NOTIFICATION_EMAIL', settings.DEFAULT_FROM_EMAIL)
    ctx = _email_context(application)
    html = render_to_string('emails/careers/admin_notification.html', ctx)
    text = render_to_string('emails/careers/admin_notification.txt', ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [to_email])
    msg.attach_alternative(html, 'text/html')
    msg.send()


def send_application_acknowledgement(application):
    subject = _("Application Received: %(job)s at VTech") % {
        'job': application.job.title,
    }
    ctx = _email_context(application)
    html = render_to_string('emails/careers/acknowledgement.html', ctx)
    text = render_to_string('emails/careers/acknowledgement.txt', ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [application.email])
    msg.attach_alternative(html, 'text/html')
    msg.send()


def send_application_status_update(application):
    subject = _("Application Status Update: %(job)s at VTech") % {
        'job': application.job.title,
    }
    ctx = _email_context(application)
    html = render_to_string('emails/careers/status_update.html', ctx)
    text = render_to_string('emails/careers/status_update.txt', ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [application.email])
    msg.attach_alternative(html, 'text/html')
    msg.send()
