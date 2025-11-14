from django.contrib import admin
from django.contrib import messages
from .models import ContactMessage


@admin.action(description='Mark selected messages as resolved')
def mark_resolved(modeladmin, request, queryset):
    """Admin action to mark contact messages as resolved."""
    count = queryset.update(is_resolved=True)
    if count > 0:
        modeladmin.message_user(request, f'Successfully marked {count} message(s) as resolved.', messages.SUCCESS)


@admin.action(description='Mark selected messages as unresolved')
def mark_unresolved(modeladmin, request, queryset):
    """Admin action to mark contact messages as unresolved."""
    count = queryset.update(is_resolved=False)
    if count > 0:
        modeladmin.message_user(request, f'Successfully marked {count} message(s) as unresolved.', messages.SUCCESS)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'is_resolved', 'created_at')
    list_display_links = ('subject', 'name')
    list_filter = ('is_resolved', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    actions = [mark_resolved, mark_unresolved]
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email')
        }),
        ('Message', {
            'fields': ('subject', 'message')
        }),
        ('Status', {
            'fields': ('is_resolved', 'created_at')
        }),
    )

# Register your models here.
