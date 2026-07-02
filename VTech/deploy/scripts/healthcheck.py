#!/usr/bin/env python
import http.client
import os
import sys

host = os.environ.get("HEALTH_CHECK_HOST", "localhost")
port = int(os.environ.get("HEALTH_CHECK_PORT", 8000))
path = os.environ.get("HEALTH_CHECK_PATH", "/health/")

try:
    conn = http.client.HTTPConnection(host, port, timeout=5)
    conn.request("GET", path)
    resp = conn.getresponse()
    if resp.status == 200:
        sys.exit(0)
    sys.exit(1)
except Exception:
    sys.exit(1)