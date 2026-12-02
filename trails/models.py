from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Trail(models.Model):
    class Difficulty(models.TextChoices):
        GREEN = 'Green'
        BLUE = 'Blue'
        BLACK = 'Black Diamond'
        DOUBLE_BLACK = 'Double Black'

    class Status(models.TextChoices):
        OPEN = 'Open'
        MAINTENANCE = 'Maintenance'
        CLOSED = 'Temporarily Closed'

    name = models.CharField(max_length=100, unique=True)
    location_name = models.CharField(max_length=100)
    difficulty_level = models.CharField(max_length=20, choices=Difficulty)
    length_km = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'), message='Length must be greater than 0.')],
    )
    elev_gain_m = models.PositiveIntegerField(default=0)
    transport_guide = models.TextField(help_text='Habal-habal / shuttle instructions to reach the trailhead.')
    status = models.CharField(max_length=20, choices=Status, default=Status.OPEN)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='trails'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    @property
    def difficulty_css(self):
        return {
            'Green': 'green',
            'Blue': 'blue',
            'Black Diamond': 'black',
            'Double Black': 'double',
        }.get(self.difficulty_level, '')

    @property
    def status_css(self):
        return {
            'Open': 'open',
            'Maintenance': 'maintenance',
            'Temporarily Closed': 'closed',
        }.get(self.status, '')

    def get_absolute_url(self):
        return reverse('trails:detail', args=[self.pk])

    def __str__(self):
        return self.name


class TrailReview(models.Model):
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trail_reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [models.UniqueConstraint(fields=['trail', 'user'], name='unique_user_trail_review')]

    def __str__(self):
        return f'{self.user} - {self.trail} ({self.rating}/5)'


class HazardReport(models.Model):
    class HazardType(models.TextChoices):
        TREE = 'Fallen Tree'
        MUDSLIDE = 'Mudslide/Erosion'
        OBSTRUCTION = 'Trail Obstruction'
        FEE = 'Fee Change'

    class Status(models.TextChoices):
        PENDING = 'Pending'
        VERIFIED = 'Verified'
        RESOLVED = 'Resolved'
        DISMISSED = 'Dismissed'

    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='hazard_reports')
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='hazard_reports')
    hazard_type = models.CharField(max_length=40, choices=HazardType)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status, default=Status.PENDING)
    reported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-reported_at']

    @property
    def status_css(self):
        return {
            'Pending': 'maintenance',
            'Verified': 'closed',
            'Resolved': 'open',
            'Dismissed': 'black',
        }.get(self.status, '')

    def __str__(self):
        return f'{self.hazard_type} on {self.trail} ({self.status})'
