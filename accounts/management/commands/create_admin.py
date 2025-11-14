"""
Management command to create a superuser for admin access.
Usage: python manage.py create_admin
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Creates a superuser for admin access'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            default='admin',
            help='Username for the superuser (default: admin)'
        )
        parser.add_argument(
            '--email',
            type=str,
            default='admin@mseportal.com',
            help='Email for the superuser (default: admin@mseportal.com)'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='admin123',
            help='Password for the superuser (default: admin123)'
        )
        parser.add_argument(
            '--no-input',
            action='store_true',
            help='Use default values without prompting'
        )

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        no_input = options['no_input']

        # Check if superuser already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f'User "{username}" already exists. Skipping creation.')
            )
            user = User.objects.get(username=username)
            if not user.is_superuser:
                user.is_superuser = True
                user.is_staff = True
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Updated user "{username}" to superuser status.')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(f'User "{username}" is already a superuser.')
                )
            return

        # Create superuser
        try:
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password
            )
            self.stdout.write(
                self.style.SUCCESS(f'Successfully created superuser "{username}"')
            )
            
            # Create a basic profile for the admin (optional)
            try:
                UserProfile.objects.create(
                    user=user,
                    mse_name='Administrator',
                    registration_number=f'ADMIN-{user.id}',
                    contact_number='0000000000'
                )
                self.stdout.write(
                    self.style.SUCCESS(f'Created profile for superuser "{username}"')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(f'Could not create profile: {e}')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error creating superuser: {e}')
            )

