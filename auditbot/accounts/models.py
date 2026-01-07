from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    # We inherit from AbstractUser, so we get username, password, email for free.
    # We can add extra fields here.
    is_auditor = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.username
