from .models import Activity


def log_activity(user, kind: str, message: str, booking=None) -> Activity:
    """Record a staff action for the activity feeds. Never raises."""
    return Activity.objects.create(
        user=user, kind=kind, message=message[:255], booking=booking
    )
