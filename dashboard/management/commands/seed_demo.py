from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile
from licenses.models import LicenseApplication
from notifications.models import Notification
from django.utils import timezone
from datetime import date, timedelta


class Command(BaseCommand):
    help = "Seed demo data including admin (admin/admin123) and sample users/applications."

    def handle(self, *args, **options):
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created superuser admin/admin123'))
        else:
            self.stdout.write('Superuser admin already exists')

        # Create sample users
        for i in range(1, 4):
            username = f'user{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username, f'{username}@example.com', 'password123')
                UserProfile.objects.create(
                    user=user,
                    mse_name=f'MSE {i} Pvt Ltd',
                    registration_number=f'REG{i:04d}',
                    contact_number=f'999000{i:03d}',
                    city='CityX',
                    state='StateY',
                    pincode='123456',
                )
                self.stdout.write(self.style.SUCCESS(f'Created {username}/password123'))
            else:
                user = User.objects.get(username=username)

            profile = getattr(user, 'profile', None)
            contact_phone = getattr(profile, 'contact_number', '9990000000')
            mse_name = getattr(profile, 'mse_name', f'MSE {i} Pvt Ltd')
            business_address = f'Plot {i}, Industrial Estate, CityX'

            # Create applications
            for j in range(1, 3):
                ln = f'LIC-{i}{j:03d}'
                application, created = LicenseApplication.objects.get_or_create(
                    license_number=ln,
                    defaults={
                        'applicant': user,
                        'mse_name': mse_name,
                        'owner_name': user.get_full_name() or user.username,
                        'business_type': 'SERVICE' if j % 2 == 0 else 'MANUFACTURING',
                        'business_address': business_address,
                        'contact_email': user.email,
                        'contact_phone': contact_phone,
                        'udyam_number': f'UDYAM-{i}{j:04d}',
                        'declaration': True,
                        'license_type': 'SERVICE' if j % 2 == 0 else 'MANUFACTURING',
                        'issue_date': date.today() - timedelta(days=365),
                        'expiry_date': date.today() + timedelta(days=180),
                        'is_renewal': False,
                        'status': LicenseApplication.STATUS_APPROVED if j % 2 == 0 else LicenseApplication.STATUS_PENDING,
                    },
                )
                if not created:
                    application.mse_name = mse_name
                    application.owner_name = user.get_full_name() or user.username
                    application.business_type = 'SERVICE' if j % 2 == 0 else 'MANUFACTURING'
                    application.business_address = business_address
                    application.contact_email = user.email
                    application.contact_phone = contact_phone
                    application.udyam_number = f'UDYAM-{i}{j:04d}'
                    application.declaration = True
                    application.license_type = 'SERVICE' if j % 2 == 0 else 'MANUFACTURING'
                    application.save()

        # Notifications
        if Notification.objects.count() == 0:
            Notification.objects.create(title='Portal Launched', body='Welcome to the MSE Portal!', is_active=True)
            Notification.objects.create(title='Maintenance Window', body='Scheduled maintenance on 25th.', is_active=True)

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))


