from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
    PasswordChangeView, PasswordChangeDoneView,
)
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.translation import gettext
from django_ratelimit.decorators import ratelimit

from .forms import CustomUserCreationForm, CustomUserChangeForm, ProfileForm, LoginForm
from .models import CustomUser, Profile
from .utils import email_verification_token

UserModel = get_user_model()


@ratelimit(key='ip', rate='3/h', method='POST', block=True)
def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')

    form = CustomUserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        send_verification_email(request, user)
        messages.success(
            request,
            gettext("Account created! Please check your email to verify your account.")
        )
        return redirect('accounts:login')

    return render(request, 'accounts/register.html', {'form': form})


def send_verification_email(request, user):
    token = email_verification_token.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    verification_url = request.build_absolute_uri(
        reverse('accounts:verify_email', kwargs={'uidb64': uid, 'token': token})
    )
    subject = gettext("Verify your email address")
    message = render_to_string('accounts/emails/verify_email.txt', {
        'user': user,
        'verification_url': verification_url,
    })
    html_message = render_to_string('accounts/emails/verify_email.html', {
        'user': user,
        'verification_url': verification_url,
    })
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], html_message=html_message)


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = UserModel.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, UserModel.DoesNotExist):
        user = None

    if user and email_verification_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, gettext("Email verified! You can now log in."))
        return redirect('accounts:login')
    else:
        messages.error(request, gettext("Verification link is invalid or expired."))
        return redirect('accounts:register')


@ratelimit(key='ip', rate='3/h', method='POST', block=True)
def resend_verification(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = UserModel.objects.get(email=email, is_active=False)
            send_verification_email(request, user)
            messages.success(request, gettext("Verification email sent."))
        except UserModel.DoesNotExist:
            messages.error(request, gettext("No inactive account found with that email."))
        return redirect('accounts:login')
    return render(request, 'accounts/resend_verification.html')


@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='dispatch')
class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = 'accounts/login.html'

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            self.request.session.set_expiry(0)
        self.request.session['last_activity'] = timezone.now().isoformat()
        return super().form_valid(form)

    def get_success_url(self):
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url
        return reverse_lazy('accounts:profile')


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('core:home')


@login_required
def profile(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    user_form = CustomUserChangeForm(request.POST or None, request.FILES or None, instance=user)
    profile_form = ProfileForm(request.POST or None, instance=profile)

    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, gettext("Profile updated successfully!"))
        return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@method_decorator(ratelimit(key='user', rate='5/h', method='POST', block=True), name='dispatch')
class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:password_change_done')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, gettext("Password changed successfully!"))
        return response


class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'accounts/password_change_done.html'


@method_decorator(ratelimit(key='ip', rate='3/h', method='POST', block=True), name='dispatch')
class CustomPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/emails/password_reset.txt'
    html_email_template_name = 'accounts/emails/password_reset.html'
    subject_template_name = 'accounts/emails/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')

    def form_valid(self, form):
        messages.success(self.request, gettext("Password reset link sent to your email."))
        return super().form_valid(form)


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


@method_decorator(ratelimit(key='ip', rate='5/h', method='POST', block=True), name='dispatch')
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'
