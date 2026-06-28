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
