from rest_framework import mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Booking
from .permissions import IsAttendee
from .serializers import BookingSerializer, BookingSummarySerializer


class BookingViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated, IsAttendee]

    def get_queryset(self):
        return Booking.objects.select_related("event", "user").filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"], url_path="my-tickets")
    def my_tickets(self, request):
        bookings = self.get_queryset()
        serializer = BookingSummarySerializer(bookings, many=True)
        return Response(serializer.data)
