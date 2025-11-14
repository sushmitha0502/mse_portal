from django.db import models


class Notification(models.Model):
    title = models.CharField(max_length=255)
    body = models.TextField()
    attachment = models.FileField(upload_to='notifications/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

# Create your models here.
