from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Booking
from .tasks import send_booking_confirmation_email


@receiver(post_save, sender=Booking)
def queue_booking_confirmation(sender, instance, created, **kwargs):
    if created:
        try:
            send_booking_confirmation_email.delay(instance.pk)
        except Exception as e:
            # Gracefully handle Celery unavailability (Redis not running, etc.)
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Failed to queue booking confirmation email: {e}")
