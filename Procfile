web: gunicorn hr_xen_landing_backend.wsgi:application --bind 0.0.0.0:$PORT
worker: celery -A hr_xen_landing_backend worker --loglevel=info
