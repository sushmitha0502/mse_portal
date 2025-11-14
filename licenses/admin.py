from django.contrib import admin
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import LicenseApplication


@admin.action(description='Approve selected license applications')
def approve_applications(modeladmin, request, queryset):
    """Admin action to approve license applications."""
    count = 0
    for application in queryset:
        if application.status != LicenseApplication.STATUS_APPROVED:
            application.status = LicenseApplication.STATUS_APPROVED
            # Set issue date if not set
            if not application.issue_date:
                application.issue_date = timezone.localdate()
            # Set expiry date if not set
            if not application.expiry_date:
                application.expiry_date = application.issue_date + timedelta(days=365)
            application.save()
            count += 1
    
    if count > 0:
        modeladmin.message_user(request, f'Successfully approved {count} application(s).', messages.SUCCESS)
    else:
        modeladmin.message_user(request, 'No applications were approved. They may already be approved.', messages.WARNING)


@admin.action(description='Reject selected license applications')
def reject_applications(modeladmin, request, queryset):
    """Admin action to reject license applications."""
    count = queryset.exclude(status=LicenseApplication.STATUS_REJECTED).update(status=LicenseApplication.STATUS_REJECTED)
    if count > 0:
        modeladmin.message_user(request, f'Successfully rejected {count} application(s).', messages.SUCCESS)
    else:
        modeladmin.message_user(request, 'No applications were rejected. They may already be rejected.', messages.WARNING)


@admin.action(description='Mark selected applications as pending')
def mark_pending(modeladmin, request, queryset):
    """Admin action to mark applications as pending."""
    count = queryset.exclude(status=LicenseApplication.STATUS_PENDING).update(status=LicenseApplication.STATUS_PENDING)
    if count > 0:
        modeladmin.message_user(request, f'Successfully marked {count} application(s) as pending.', messages.SUCCESS)
    else:
        modeladmin.message_user(request, 'No applications were changed. They may already be pending.', messages.WARNING)


@admin.register(LicenseApplication)
class LicenseApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'application_id',
        'license_number',
        'applicant',
        'mse_name',
        'business_type',
        'status',
        'issue_date',
        'expiry_date',
        'is_renewal',
        'created_at',
    )
    list_display_links = ('application_id', 'license_number')
    search_fields = (
        'application_id', 
        'license_number', 
        'mse_name', 
        'owner_name', 
        'applicant__username', 
        'applicant__email',
        'applicant__profile__registration_number'
    )
    list_filter = (
        'status',
        'business_type', 
        'is_renewal', 
        'issue_date', 
        'expiry_date', 
        'created_at',
        'license_type'
    )
    readonly_fields = ('application_id', 'created_at', 'updated_at')
    actions = [approve_applications, reject_applications, mark_pending]
    
    fieldsets = (
        ('Identifiers', {
            'fields': ('application_id', 'license_number')
        }),
        ('Applicant/User', {
            'fields': ('applicant',)
        }),
        ('Business Info', {
            'fields': (
                'mse_name', 
                'owner_name', 
                'business_type', 
                'business_address', 
                'contact_email', 
                'contact_phone', 
                'udyam_number', 
                'declaration'
            )
        }),
        ('License Details', {
            'fields': (
                'license_type', 
                'issue_date', 
                'expiry_date', 
                'is_renewal', 
                'status', 
                'remarks'
            )
        }),
        ('Documents', {
            'fields': ('document', 'certificate')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        qs = super().get_queryset(request)
        return qs.select_related('applicant', 'applicant__profile')
    
    def get_readonly_fields(self, request, obj=None):
        """Make license_number readonly if application is approved."""
        readonly = list(self.readonly_fields)
        if obj and obj.status == LicenseApplication.STATUS_APPROVED:
            readonly.append('license_number')
        return readonly

# Register your models here.
