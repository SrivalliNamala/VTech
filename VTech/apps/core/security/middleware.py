from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone


class SecurityHeadersMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        csp = (
            "default-src 'self';"
            "script-src 'self' https://cdn.jsdelivr.net https://unpkg.com https://www.google.com "
            "https://www.gstatic.com https://www.googletagmanager.com 'unsafe-inline' 'unsafe-eval';"
            "style-src 'self' https://cdn.jsdelivr.net https://unpkg.com https://fonts.googleapis.com "
            "https://www.google.com 'unsafe-inline';"
            "font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com data:;"
            "img-src 'self' data: https: blob:;"
            "connect-src 'self' https://www.google-analytics.com https://www.gstatic.com https://*.sentry.io;"
            "frame-src 'self' https://www.google.com https://www.youtube.com;"
            "object-src 'none';"
            "base-uri 'self';"
            "form-action 'self';"
            "frame-ancestors 'none';"
        )
        response['Content-Security-Policy'] = csp
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = (
            'camera=(), microphone=(), geolocation=(), interest-cohort=()'
        )
        response['Cross-Origin-Opener-Policy'] = 'same-origin'
        response['Cross-Origin-Resource-Policy'] = 'same-origin'
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        return response


class SessionSecurityMiddleware(MiddlewareMixin):
    idle_timeout = getattr(settings, 'SESSION_IDLE_TIMEOUT', 1800)

    def process_request(self, request):
        if request.user.is_authenticated:
            last_activity = request.session.get('last_activity')
            if last_activity:
                if isinstance(last_activity, str):
                    from datetime import datetime
                    last_activity = datetime.fromisoformat(last_activity)
                elapsed = (timezone.now() - last_activity).total_seconds()
                if elapsed > self.idle_timeout:
                    from django.contrib.auth import logout
                    logout(request)
                    return
            request.session['last_activity'] = timezone.now().isoformat()
