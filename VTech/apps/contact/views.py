from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views.generic import FormView
from django_ratelimit.decorators import ratelimit

from ..core.models import ContactInfo, SiteSetting

from .forms import InquiryForm
from .utils import send_inquiry_autoreply, send_inquiry_notification


@method_decorator(ratelimit(key='ip', rate='5/10m', method='POST', block=True), name='dispatch')
class ContactView(FormView):
    template_name = 'core/contact.html'
    form_class = InquiryForm

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['contact_infos'] = ContactInfo.objects.all()
        ctx['site_settings'] = SiteSetting.objects.first()
        ctx['recaptcha_site_key'] = settings.RECAPTCHA_SITE_KEY
        return ctx

    def form_valid(self, form):
        inquiry = form.save(commit=False)
        inquiry.ip_address = self.request.META.get('REMOTE_ADDR')
        inquiry.user_agent = self.request.META.get('HTTP_USER_AGENT', '')[:500]
        inquiry.save()
        try:
            send_inquiry_notification(inquiry)
            send_inquiry_autoreply(inquiry)
        except Exception:
            pass
        messages.success(self.request, 'Thank you for your message! We have sent a confirmation to your email and will get back to you within 24 hours.')
        return redirect('contact:contact')

    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return self.render_to_response(self.get_context_data(form=form))
