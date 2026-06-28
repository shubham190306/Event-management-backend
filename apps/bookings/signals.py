from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction
from django.db.models import F

from .models import Booking
from apps.events.models import Event
from .tasks import send_booking_confirmation_email


@receiver(post_save, sender=Booking)
def update_ticket_count_on_booking(sender, instance, created, **kwargs):
    if created:
        with transaction.atomic():
            event = Event.objects.select_for_update().get(pk=instance.event_id)
            event.available_tickets = max(0, event.available_tickets - instance.ticket_quantity)
            event.save(update_fields=['available_tickets'])


@receiver(post_delete, sender=Booking)
def update_ticket_count_on_booking_cancel(sender, instance, **kwargs):
    with transaction.atomic():
        event = Event.objects.select_for_update().get(pk=instance.event_id)
        event.available_tickets = min(
            event.total_tickets,
            event.available_tickets + instance.ticket_quantity
        )
        event.save(update_fields=['available_tickets'])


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
