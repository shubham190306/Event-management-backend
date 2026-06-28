from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Event(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    total_tickets = models.PositiveIntegerField()
    available_tickets = models.PositiveIntegerField()
    is_cancelled = models.BooleanField(default=False)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organized_events")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("starts_at",)
        constraints = [
            models.CheckConstraint(
                check=models.Q(ends_at__gt=models.F('starts_at')),
                name='event_ends_after_starts'
            ),
            models.CheckConstraint(
                check=models.Q(available_tickets__gte=0) &
                      models.Q(available_tickets__lte=models.F('total_tickets')),
                name='valid_ticket_count'
            ),
        ]
        indexes = [
            models.Index(fields=['starts_at'], name='event_start_idx'),
            models.Index(fields=['ends_at'], name='event_end_idx'),
            models.Index(fields=['category'], name='event_category_idx'),
            models.Index(fields=['location'], name='event_location_idx'),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        if self.ends_at <= self.starts_at:
            raise ValidationError("Event end time must be after the start time.")

    @property
    def is_upcoming(self):
        return self.starts_at >= timezone.now() and not self.is_cancelled

    def save(self, *args, **kwargs):
        # Ensure available_tickets is initialized and never exceeds total_tickets
        if self.available_tickets is None:
            self.available_tickets = self.total_tickets
        # Keep available_tickets <= total_tickets
        if self.available_tickets > self.total_tickets:
            self.available_tickets = self.total_tickets
        super().save(*args, **kwargs)
