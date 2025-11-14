from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import LicenseApplication
from .forms import LicenseApplicationForm, LicenseRenewalForm


@login_required
def list_applications(request):
    query = request.GET.get('q') or ''
    status = request.GET.get('status') or ''
    applications = LicenseApplication.objects.filter(applicant=request.user)
    if query:
        applications = applications.filter(license_number__icontains=query)
    if status:
        applications = applications.filter(status=status)
    return render(request, 'licenses/list.html', {'applications': applications})


@login_required
def apply_license(request):
    if request.method == 'POST':
        form = LicenseApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.applicant = request.user
            application.is_renewal = False
            application.contact_email = application.contact_email or request.user.email
            application.owner_name = application.owner_name or request.user.get_full_name() or request.user.username
            application.license_type = application.business_type or application.license_type
            application.save()
            expiry_display = application.expiry_date.strftime('%b %d, %Y') if application.expiry_date else 'N/A'
            messages.success(
                request,
                f'License application submitted. Application ID: {application.application_id}, License #: {application.license_number}, Expiry: {expiry_display}.',
            )
            return redirect('licenses:list')
    else:
        initial = {
            'mse_name': getattr(getattr(request.user, 'profile', None), 'mse_name', ''),
            'contact_email': request.user.email,
            'contact_phone': getattr(getattr(request.user, 'profile', None), 'contact_number', ''),
            'owner_name': request.user.get_full_name() or request.user.username,
            'business_type': 'SERVICE',
        }
        form = LicenseApplicationForm(initial=initial)
    return render(request, 'licenses/apply.html', {'form': form})


@login_required
def renew_license_lookup(request):
    if request.method == 'POST':
        license_number = (request.POST.get('license_number') or '').strip()
        if not license_number:
            messages.error(request, 'Please enter a license number to renew.')
        else:
            try:
                LicenseApplication.objects.get(license_number__iexact=license_number, applicant=request.user)
                return redirect('licenses:renew', license_number=license_number)
            except LicenseApplication.DoesNotExist:
                messages.error(request, 'No license found with that number in your account. Please check and try again.')
    return render(request, 'licenses/renew_lookup.html')


@login_required
def renew_license(request, license_number: str):
    existing = get_object_or_404(
        LicenseApplication, license_number__iexact=license_number, applicant=request.user
    )
    base_date = existing.expiry_date or timezone.localdate()
    if base_date < timezone.localdate():
        base_date = timezone.localdate()
    new_expiry = base_date + timedelta(days=365)
    if request.method == 'POST':
        form = LicenseRenewalForm(request.POST, request.FILES, instance=existing)
        if form.is_valid():
            renewal = form.save(commit=False)
            if request.FILES.get('document'):
                renewal.document = request.FILES['document']
            renewal.expiry_date = new_expiry
            renewal.status = LicenseApplication.STATUS_PENDING
            renewal.is_renewal = True
            renewal.save()
            expiry_display = renewal.expiry_date.strftime('%b %d, %Y') if renewal.expiry_date else 'N/A'
            messages.success(
                request,
                f'Renewal submitted for license {renewal.license_number}. New expiry date: {expiry_display}.',
            )
            return redirect('licenses:list')
    else:
        form = LicenseRenewalForm(instance=existing)
    return render(request, 'licenses/renew.html', {'form': form, 'existing': existing, 'new_expiry': new_expiry})


@login_required
def application_detail(request, pk: int):
    application = get_object_or_404(LicenseApplication, pk=pk, applicant=request.user)
    return render(request, 'licenses/detail.html', {'application': application})

# Create your views here.
