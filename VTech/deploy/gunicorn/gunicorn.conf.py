import multiprocessing
import os

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
timeout = 120
graceful_timeout = 30
keepalive = 5
max_requests = 1000
max_requests_jitter = 50
worker_connections = 1000

accesslog = "/app/logs/gunicorn_access.log"
errorlog = "/app/logs/gunicorn_error.log"
loglevel = os.environ.get("GUNICORN_LOG_LEVEL", "info")
access_log_format = '%({x-forwarded-for}i)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

forwarded_allow_ips = "*"
proxy_allow_ips = "*"
secure_scheme_headers = {"X-Forwarded-Proto": "https"}

capture_output = True
enable_stdio_inheritance = True

preload_app = True

def on_starting(server):
    server.log.info("Starting VTech Gunicorn server")

def on_exit(server):
    server.log.info("Shutting down VTech Gunicorn server")