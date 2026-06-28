from django.utils import timezone
from rest_framework import mixins, permissions, viewsets

from apps.accounts.permissions import IsOrganizer

from .filters import EventFilter
from .models import Event
from .permissions import IsOrganizerOwnerOrReadOnly
from .serializers import EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    filterset_class = EventFilter
    search_fields = ("title", "description", "location", "category")
    ordering_fields = ("starts_at", "available_tickets", "created_at")
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Event.objects.select_related("organizer").filter(is_cancelled=False, starts_at__gte=timezone.now())

    def get_permissions(self):
        if self.action == "create":
            return [permissions.IsAuthenticated(), IsOrganizer()]
        if self.action in {"update", "partial_update", "destroy"}:
            return [permissions.IsAuthenticated(), IsOrganizerOwnerOrReadOnly()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)
