from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOrganizerOwnerOrReadOnly(BasePermission):
    message = "Only the organizer who created this event can modify it."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "role", None) == "organizer" and obj.organizer_id == user.id)
