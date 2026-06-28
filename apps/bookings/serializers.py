from django.db import transaction, IntegrityError
from django.utils import timezone
from rest_framework import serializers

from apps.accounts.models import User
from apps.events.models import Event

from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    event = serializers.PrimaryKeyRelatedField(queryset=Event.objects.select_related("organizer"))
    user = serializers.ReadOnlyField(source="user.email")

    class Meta:
        model = Booking
        fields = ("id", "user", "event", "ticket_quantity", "payment_status", "created_at", "updated_at")
        read_only_fields = ("id", "user", "payment_status", "created_at", "updated_at")

    def validate_ticket_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Ticket quantity must be at least 1.")
        return value

    def validate(self, attrs):
        event = attrs["event"]
        ticket_quantity = attrs["ticket_quantity"]
        if event.starts_at <= timezone.now():
            raise serializers.ValidationError({"event": "You can only book upcoming events."})
        if event.is_cancelled:
            raise serializers.ValidationError({"event": "This event has been cancelled."})
        if ticket_quantity > event.available_tickets:
            raise serializers.ValidationError({"ticket_quantity": "Not enough tickets available."})
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        user = request.user
        event = validated_data["event"]
        ticket_quantity = validated_data["ticket_quantity"]

        with transaction.atomic():
            locked_event = Event.objects.select_for_update().get(pk=event.pk)
            if locked_event.starts_at <= timezone.now():
                raise serializers.ValidationError({"event": "You can only book upcoming events."})
            if locked_event.available_tickets < ticket_quantity:
                raise serializers.ValidationError({"ticket_quantity": "Not enough tickets available."})

            locked_event.available_tickets -= ticket_quantity
            locked_event.save(update_fields=["available_tickets"])
            try:
                booking = Booking.objects.create(user=user, event=locked_event, ticket_quantity=ticket_quantity)
            except IntegrityError:
                # In case of the unique constraint (user/event) or concurrent insert
                raise serializers.ValidationError({"non_field_errors": "You already have a booking for this event."})

        return booking


class BookingSummarySerializer(serializers.ModelSerializer):
    event_title = serializers.CharField(source="event.title", read_only=True)
    event_location = serializers.CharField(source="event.location", read_only=True)

    class Meta:
        model = Booking
        fields = ("id", "event_title", "event_location", "ticket_quantity", "payment_status", "created_at")
