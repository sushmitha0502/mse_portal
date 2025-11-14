from .models import Notification


def active_notifications(request):
    try:
        notifications = Notification.objects.filter(is_active=True)[:10]
    except Exception:
        # Return empty list if database query fails (e.g., during migrations)
        notifications = []
    return {
        'active_notifications': notifications
    }


