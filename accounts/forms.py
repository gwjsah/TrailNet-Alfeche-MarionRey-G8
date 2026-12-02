from pathlib import Path
import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.files.uploadedfile import UploadedFile

User = get_user_model()


class RiderRegistrationForm(UserCreationForm):
    """Registration form for new TrailNet accounts with email uniqueness check."""

    full_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ('username', 'full_name', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_RIDER
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    """Form allowing logged-in users to update their own profile details."""

    MAX_PHOTO_BYTES = 2 * 1024 * 1024
    ALLOWED_PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}

    class Meta:
        model = User
        fields = (
            'full_name',
            'mtb_discipline',
            'contact_number',
            'emergency_contact',
            'bike_setup',
            'profile_photo',
        )
        help_texts = {
            'emergency_contact': 'Name and phone number of someone we can reach if you are hurt on the trail.',
            'bike_setup': 'e.g., 2024 Giant Trance X 29er',
            'profile_photo': 'JPG, PNG, or WebP image up to 2 MB.',
        }

    def clean_contact_number(self):
        number = self.cleaned_data.get('contact_number', '').strip()
        if number and not re.fullmatch(r'[0-9+\-\s()]{7,20}', number):
            raise forms.ValidationError(
                'Enter a valid contact number (7–20 digits, spaces, +, -, or parentheses).'
            )
        return number

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if not photo or not isinstance(photo, UploadedFile):
            return photo
        ext = Path(photo.name).suffix.lower()
        if ext not in self.ALLOWED_PHOTO_EXTENSIONS:
            raise forms.ValidationError('Profile photo must be a JPG, PNG, or WebP image.')
        if photo.content_type and not photo.content_type.startswith('image/'):
            raise forms.ValidationError('Uploaded file must be a valid image.')
        if photo.size > self.MAX_PHOTO_BYTES:
            raise forms.ValidationError('Profile photo must be 2 MB or smaller.')
        return photo
