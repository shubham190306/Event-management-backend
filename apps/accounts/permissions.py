from rest_framework.permissions import BasePermission


class IsOrganizer(BasePermission):
    message = "You must be an organizer to perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "role", None) == "organizer")
