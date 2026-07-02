import os

from django.db import connection
from django.http import JsonResponse


def health_check(request):
    status = {"status": "ok", "version": "1.0.0"}

    db_status = "ok"
    try:
        connection.ensure_connection()
    except Exception:
        db_status = "error"
    status["database"] = db_status

    status["environment"] = os.environ.get("DJANGO_ENV", "unknown")

    http_code = 200 if db_status == "ok" else 503
    return JsonResponse(status, status=http_code)