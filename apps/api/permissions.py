from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwner(BasePermission):
    message = "Owner access required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_owner)


class IsStaff(BasePermission):
    """Agent or owner."""

    message = "Staff access required."

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.can_act_as_agent
        )


class IsClient(BasePermission):
    message = "Client access required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_client)


class IsOwnerOrReadOnlyStaff(BasePermission):
    """Read for everyone, writes only for owner."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_owner)
