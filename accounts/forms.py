from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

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

    class Meta:
        model = User
        fields = ('full_name', 'mtb_discipline', 'emergency_contact')
        help_texts = {
            'emergency_contact': 'Name and phone number of someone we can reach if you are hurt on the trail.',
        }
