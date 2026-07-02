from django import forms
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .models import Inquiry


class InquiryForm(forms.ModelForm):
    honeypot = forms.CharField(
        required=False,
        widget=forms.HiddenInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}),
        label=_("Leave empty"),
    )
    timestamp = forms.IntegerField(
        required=False,
        widget=forms.HiddenInput(),
    )
    recaptcha_token = forms.CharField(
        required=False,
        widget=forms.HiddenInput(attrs={'id': 'recaptcha_token'}),
    )

    class Meta:
        model = Inquiry
        fields = ['name', 'email', 'phone', 'company', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1 (555) 000-0000'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company Name (optional)'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Tell us about your project...', 'rows': 5}),
        }

    def clean_honeypot(self):
        hp = self.cleaned_data.get('honeypot')
        if hp:
            raise forms.ValidationError(_("Spam detected."))
        return hp

    def clean_timestamp(self):
        ts = self.cleaned_data.get('timestamp')
        if ts:
            now_ts = int(timezone.now().timestamp())
            elapsed = now_ts - ts
            if elapsed < 3:
                raise forms.ValidationError(_("Form submitted too quickly. Please try again."))
        return ts

    def clean_recaptcha_token(self):
        token = self.cleaned_data.get('recaptcha_token')
        if not token:
            if not settings.DEBUG:
                raise forms.ValidationError(_("reCAPTCHA verification failed. Please try again."))
            return token

        import requests
        resp = requests.post('https://www.google.com/recaptcha/api/siteverify', data={
            'secret': settings.RECAPTCHA_SECRET_KEY,
            'response': token,
        })
        result = resp.json()
        if not result.get('success'):
            raise forms.ValidationError(_("reCAPTCHA verification failed. Please try again."))
        if result.get('score', 0) < settings.RECAPTCHA_THRESHOLD:
            raise forms.ValidationError(_("Submitting activity looks suspicious. Please try again later."))
        return token
