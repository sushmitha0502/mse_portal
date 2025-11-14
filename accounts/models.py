from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    mse_name = models.CharField(max_length=255)
    registration_number = models.CharField(max_length=50, unique=True)
    contact_number = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)

    def __str__(self) -> str:
        return f'{self.mse_name} ({self.registration_number})'

# Create your models here.
