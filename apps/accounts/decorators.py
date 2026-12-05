from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import User


def role_required(*roles):
    """Allow the view only for the given roles. Owners pass staff-only checks."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied("You do not have access to this area.")
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


# Clients only.
client_required = role_required(User.Role.CLIENT)

# Agents and owners (owners may cover agent duties).
staff_required = role_required(User.Role.AGENT, User.Role.OWNER)

# Owner only.
owner_required = role_required(User.Role.OWNER)
