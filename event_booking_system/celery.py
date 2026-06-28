import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "event_booking_system.settings")

app = Celery("event_booking_system")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
