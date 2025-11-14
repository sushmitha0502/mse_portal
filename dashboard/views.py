from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone

from contact.models import ContactMessage
from licenses.models import LicenseApplication
from notifications.models import Notification


@login_required
def home(request):
    apps_qs = LicenseApplication.objects.filter(applicant=request.user)
    context = {
        'total_apps': apps_qs.count(),
        'pending_apps': apps_qs.filter(status=LicenseApplication.STATUS_PENDING).count(),
        'approved_apps': apps_qs.filter(status=LicenseApplication.STATUS_APPROVED).count(),
        'rejected_apps': apps_qs.filter(status=LicenseApplication.STATUS_REJECTED).count(),
        'recent_apps': apps_qs[:5],
    }
    return render(request, 'dashboard/home.html', context)


def is_staff(user):
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(is_staff)
def analytics(request):
    total_users = User.objects.count()
    total_apps = LicenseApplication.objects.count()
    total_renewals = LicenseApplication.objects.filter(is_renewal=True).count()
    approvals = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_APPROVED).count()
    pending = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_PENDING).count()
    rejected = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_REJECTED).count()

    context = {
        'total_users': total_users,
        'total_apps': total_apps,
        'total_renewals': total_renewals,
        'approvals': approvals,
        'pending': pending,
        'rejected': rejected,
        'recent': LicenseApplication.objects.select_related('applicant')[:10],
    }
    return render(request, 'dashboard/analytics.html', context)


@login_required
@user_passes_test(is_staff)
def admin_panel(request):
    """Custom admin dashboard for approving/rejecting applications and managing messages."""
    status_filter = (request.GET.get('status') or '').upper()
    search_query = (request.GET.get('q') or '').strip()
    show_only_renewals = bool(request.GET.get('renewals'))

    applications_qs = LicenseApplication.objects.select_related('applicant', 'applicant__profile').order_by('-created_at')

    valid_statuses = {choice[0] for choice in LicenseApplication.STATUS_CHOICES}
    if status_filter and status_filter in valid_statuses:
        applications_qs = applications_qs.filter(status=status_filter)

    if show_only_renewals:
        applications_qs = applications_qs.filter(is_renewal=True)

    if search_query:
        applications_qs = applications_qs.filter(
            Q(application_id__icontains=search_query)
            | Q(license_number__icontains=search_query)
            | Q(applicant__username__icontains=search_query)
            | Q(applicant__email__icontains=search_query)
            | Q(mse_name__icontains=search_query)
            | Q(owner_name__icontains=search_query)
            | Q(applicant__profile__registration_number__icontains=search_query)
        )

    if request.method == 'POST':
        action = request.POST.get('action')
        target = request.POST.get('target')
        pk = request.POST.get('pk')

        if target == 'license' and pk:
            try:
                application = LicenseApplication.objects.get(pk=pk)
            except LicenseApplication.DoesNotExist:
                messages.error(request, 'Selected application no longer exists.')
            else:
                if action == 'approve':
                    _approve_application(application)
                    messages.success(
                        request,
                        f'Application {application.application_id} approved successfully.',
                    )
                elif action == 'reject':
                    if application.status != LicenseApplication.STATUS_REJECTED:
                        application.status = LicenseApplication.STATUS_REJECTED
                        application.save()
                        messages.success(
                            request,
                            f'Application {application.application_id} marked as rejected.',
                        )
                    else:
                        messages.info(request, 'Application is already rejected.')
                elif action == 'pending':
                    if application.status != LicenseApplication.STATUS_PENDING:
                        application.status = LicenseApplication.STATUS_PENDING
                        application.save()
                        messages.success(
                            request,
                            f'Application {application.application_id} moved back to pending.',
                        )
                    else:
                        messages.info(request, 'Application is already pending.')
                elif action == 'renew':
                    _approve_application(application, mark_renewal=True)
                    messages.success(
                        request,
                        f'Renewal processed for license {application.license_number}.',
                    )
                else:
                    messages.warning(request, 'Unknown action requested.')

        elif target == 'contact' and pk:
            try:
                contact_message = ContactMessage.objects.get(pk=pk)
            except ContactMessage.DoesNotExist:
                messages.error(request, 'Selected message no longer exists.')
            else:
                if action == 'resolve':
                    if not contact_message.is_resolved:
                        contact_message.is_resolved = True
                        contact_message.save(update_fields=['is_resolved'])
                        messages.success(request, 'Message marked as resolved.')
                    else:
                        messages.info(request, 'Message is already resolved.')
                elif action == 'unresolve':
                    if contact_message.is_resolved:
                        contact_message.is_resolved = False
                        contact_message.save(update_fields=['is_resolved'])
                        messages.success(request, 'Message marked as unresolved.')
                    else:
                        messages.info(request, 'Message is already unresolved.')
                else:
                    messages.warning(request, 'Unknown action requested for message.')

        return redirect('dashboard:admin_panel')

    applications = applications_qs[:50]
    pending_count = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_PENDING).count()
    approved_count = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_APPROVED).count()
    rejected_count = LicenseApplication.objects.filter(status=LicenseApplication.STATUS_REJECTED).count()
    renewal_count = LicenseApplication.objects.filter(is_renewal=True).count()

    contact_messages = ContactMessage.objects.order_by('-created_at')[:20]
    notifications = Notification.objects.order_by('-created_at')[:10]

    context = {
        'applications': applications,
        'status_choices': LicenseApplication.STATUS_CHOICES,
        'status_filter': status_filter,
        'search_query': search_query,
        'show_only_renewals': show_only_renewals,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'renewal_count': renewal_count,
        'contact_messages': contact_messages,
        'notifications': notifications,
    }
    return render(request, 'dashboard/admin_panel.html', context)


def _approve_application(application: LicenseApplication, mark_renewal: bool = False) -> None:
    """Helper to approve a license application."""
    application.status = LicenseApplication.STATUS_APPROVED
    today = timezone.localdate()
    application.issue_date = application.issue_date or today

    base_date = application.expiry_date or application.issue_date
    if base_date < today:
        base_date = today
    application.expiry_date = base_date + timedelta(days=365)

    if mark_renewal:
        application.is_renewal = True

    application.save()


