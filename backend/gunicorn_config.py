"""
Production Configuration
Gunicorn WSGI server configuration
"""

import multiprocessing
import os

# Server socket
bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = 'sync'
worker_connections = 1000
timeout = 120
keepalive = 5

# Process naming
proc_name = 'resospine'

# Server mechanics
daemon = False
pidfile = '/tmp/resospine.pid'
user = None
group = None
tmp_upload_dir = None

# Logging
errorlog = os.getenv('ERROR_LOG', '-')  # '-' means stderr
accesslog = os.getenv('ACCESS_LOG', '-')  # '-' means stdout
loglevel = os.getenv('LOG_LEVEL', 'info')
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process ID
raw_env = [
    f'FLASK_ENV={os.getenv("FLASK_ENV", "production")}',
]

# Server hooks
def on_starting(server):
    """Called just before the master process is initialized."""
    print("="*60)
    print("ResoSpine Production Server")
    print("="*60)
    print(f"Workers: {workers}")
    print(f"Binding: {bind}")
    print(f"Timeout: {timeout}s")
    print("="*60)

def on_reload(server):
    """Called to recycle workers during a reload via SIGHUP."""
    print("Reloading workers...")

def worker_int(worker):
    """Called when a worker receives the SIGINT or SIGQUIT signal."""
    print(f"Worker {worker.pid} received signal, shutting down...")

def worker_exit(server, worker):
    """Called when a worker is exited."""
    print(f"Worker {worker.pid} exited")

def post_worker_init(worker):
    """Called after a worker has initialized the application."""
    print(f"Worker {worker.pid} initialized successfully")
