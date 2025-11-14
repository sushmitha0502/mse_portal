from django.shortcuts import render
from .models import Notification


def list_notifications(request):
    query = request.GET.get('q') or ''
    notifications = Notification.objects.filter(is_active=True)
    if query:
        notifications = notifications.filter(title__icontains=query)
    return render(request, 'notifications/list.html', {'notifications': notifications})

# Create your views here.
