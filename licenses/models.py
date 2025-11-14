from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import get_random_string


def generate_application_id() -> str:
    return f'APP-{get_random_string(8).upper()}'


def generate_license_number() -> str:
    year = timezone.localdate().year
    for _ in range(10):
        candidate = f"MSE{year}{get_random_string(5, allowed_chars='0123456789')}"
        if not LicenseApplication.objects.filter(license_number=candidate).exists():
            return candidate
    return f"MSE{year}{get_random_string(8, allowed_chars='0123456789')}"


class LicenseApplication(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    LICENSE_TYPE_CHOICES = [
        ('MANUFACTURING', 'Manufacturing'),
        ('SERVICE', 'Service'),
        ('TRADING', 'Trading'),
    ]

    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='license_applications')
    # Unique human-readable application ID
    application_id = models.CharField(max_length=20, unique=True, editable=False, null=True, blank=True, default=None)
    # Business core fields
    mse_name = models.CharField(max_length=255, blank=True, default='')
    owner_name = models.CharField(max_length=255, blank=True, default='')
    business_type = models.CharField(max_length=50, choices=LICENSE_TYPE_CHOICES, blank=True, default='SERVICE')
    business_address = models.TextField(blank=True, default='')
    contact_email = models.EmailField(blank=True, default='')
    contact_phone = models.CharField(max_length=20, blank=True, default='')
    udyam_number = models.CharField(max_length=50, blank=True, default='')
    declaration = models.BooleanField(default=False)
    # License details
    license_number = models.CharField(max_length=50, unique=True, blank=True)
    license_type = models.CharField(max_length=50, choices=LICENSE_TYPE_CHOICES, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    is_renewal = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    document = models.FileField(upload_to='licenses/', blank=True, null=True)
    certificate = models.FileField(upload_to='certificates/', blank=True, null=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.application_id} - {self.applicant.username} ({self.status})'

    def save(self, *args, **kwargs):
        # track status change
        previous_status = None
        is_new = self.pk is None
        if not self.application_id:
            self.application_id = self._generate_application_id()
        if not self.license_number:
            self.license_number = self._generate_license_number()
        if not self.issue_date:
            self.issue_date = timezone.localdate()
        if not self.expiry_date:
            self.expiry_date = self.issue_date + timedelta(days=365)
        if not self.license_type:
            self.license_type = self.business_type or self.LICENSE_TYPE_CHOICES[0][0]

        if not is_new:
            try:
                previous = LicenseApplication.objects.get(pk=self.pk)
                previous_status = previous.status
            except LicenseApplication.DoesNotExist:
                previous_status = None
        super().save(*args, **kwargs)
        # Send emails
        try:
            if is_new:
                send_mail(
                    subject=f'[MSE Portal] Application Received: {self.application_id}',
                    message=f'Thank you for applying. Your application ID is {self.application_id}. Status: {self.status}.',
                    from_email='no-reply@mse-portal.local',
                    recipient_list=[self.contact_email or self.applicant.email],
                    fail_silently=True,
                )
            elif previous_status and previous_status != self.status:
                send_mail(
                    subject=f'[MSE Portal] Application {self.application_id} {self.status}',
                    message=f'Your application {self.application_id} status has changed to {self.status}.',
                    from_email='no-reply@mse-portal.local',
                    recipient_list=[self.contact_email or self.applicant.email],
                    fail_silently=True,
                )
        except Exception:
            # Avoid breaking save on email errors
            pass

    def _generate_application_id(self) -> str:
        # e.g., APP-AB12CD34
        return f'APP-{get_random_string(8).upper()}'

    def _generate_license_number(self) -> str:
        return generate_license_number()

# Create your models here.
