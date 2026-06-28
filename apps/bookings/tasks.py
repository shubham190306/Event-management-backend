from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Booking


@shared_task
def send_booking_confirmation_email(booking_id):
    booking = Booking.objects.select_related("user", "event").get(pk=booking_id)
    subject = f"Booking confirmed for {booking.event.title}"
    message = (
        f"Hi {booking.user.username},\n\n"
        f"Your booking for {booking.event.title} is confirmed. "
        f"Tickets reserved: {booking.ticket_quantity}.\n\n"
        f"Event starts at: {booking.event.starts_at.isoformat()}\n"
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [booking.user.email], fail_silently=True)
