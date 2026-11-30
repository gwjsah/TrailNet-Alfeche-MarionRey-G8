from django.contrib.auth.models import AbstractUser, UserManager as BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Custom manager that assigns the Administrator role to superusers."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('role', self.model.ROLE_ADMIN)
        return super().create_superuser(username, email=email, password=password, **extra_fields)


class User(AbstractUser):
    """Custom user model for TrailNet with role-based access and profile fields."""

    ROLE_RIDER = 'Rider'
    ROLE_STEWARD = 'Steward'
    ROLE_ADMIN = 'Administrator'
    ROLE_CHOICES = [(r, r) for r in (ROLE_RIDER, ROLE_STEWARD, ROLE_ADMIN)]

    DISCIPLINE_CHOICES = [
        (d, d) for d in ('Cross-Country', 'Trail', 'Enduro', 'Downhill')
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_RIDER)
    full_name = models.CharField(max_length=150, blank=True)
    mtb_discipline = models.CharField(max_length=20, choices=DISCIPLINE_CHOICES, blank=True)
    emergency_contact = models.CharField(max_length=150, blank=True)
    contact_number = models.CharField(max_length=20, blank=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    bike_setup = models.CharField(max_length=120, blank=True)

    objects = UserManager()

    def can_manage_trails(self):
        return self.is_superuser or self.role in (self.ROLE_STEWARD, self.ROLE_ADMIN)

    def __str__(self):
        return f'{self.username} ({self.role})'
