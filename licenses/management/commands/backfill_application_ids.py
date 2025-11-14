from django.core.management.base import BaseCommand
from licenses.models import LicenseApplication, generate_application_id


class Command(BaseCommand):
    help = "Populate missing application_id values for existing LicenseApplication rows."

    def handle(self, *args, **options):
        updated = 0
        for app in LicenseApplication.objects.filter(application_id__isnull=True):
            app.application_id = generate_application_id()
            app.save(update_fields=['application_id'])
            updated += 1
        self.stdout.write(self.style.SUCCESS(f'Backfilled application_id for {updated} applications.'))


