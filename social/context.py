from django.conf import settings

from .models import Notification, Topic


def community(request):
    return {
        "topics": Topic.choices,
        "google_enabled": settings.GOOGLE_ENABLED,
        "unread_notifications": (
            Notification.objects.filter(recipient=request.user, read=False).count()
            if request.user.is_authenticated else 0
        ),
    }
