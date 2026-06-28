from rest_framework import serializers

from .models import Event


class EventSerializer(serializers.ModelSerializer):
    organizer = serializers.ReadOnlyField(source="organizer.email")

    class Meta:
        model = Event
        fields = (
            "id",
            "organizer",
            "title",
            "description",
            "category",
            "location",
            "starts_at",
            "ends_at",
            "total_tickets",
            "available_tickets",
            "is_cancelled",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "organizer", "available_tickets", "created_at", "updated_at")

    def validate(self, attrs):
        starts_at = attrs.get("starts_at", getattr(self.instance, "starts_at", None))
        ends_at = attrs.get("ends_at", getattr(self.instance, "ends_at", None))
        if starts_at and ends_at and ends_at <= starts_at:
            raise serializers.ValidationError("Event end time must be after the start time.")
        return attrs

    def create(self, validated_data):
        validated_data["available_tickets"] = validated_data["total_tickets"]
        return super().create(validated_data)
