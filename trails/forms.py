from decimal import Decimal

from django import forms

from .models import HazardReport, Trail, TrailReview


def _clean_required_text(value, label):
    text = (value or '').strip()
    if not text:
        raise forms.ValidationError(f'{label} cannot be blank or whitespace only.')
    return text


class TrailForm(forms.ModelForm):
    class Meta:
        model = Trail
        fields = (
            'name', 'location_name', 'difficulty_level', 'length_km',
            'elev_gain_m', 'status', 'transport_guide',
        )
        widgets = {'transport_guide': forms.Textarea(attrs={'rows': 5})}
        error_messages = {'name': {'unique': 'A trail with this name already exists.'}}

    def clean_name(self):
        return _clean_required_text(self.cleaned_data.get('name'), 'Trail name')

    def clean_location_name(self):
        return _clean_required_text(self.cleaned_data.get('location_name'), 'Location')

    def clean_transport_guide(self):
        return _clean_required_text(self.cleaned_data.get('transport_guide'), 'Transport guide')

    def clean_length_km(self):
        length = self.cleaned_data.get('length_km')
        if length is not None and length > Decimal('500.00'):
            raise forms.ValidationError('Trail length must be 500 km or less.')
        return length

    def clean_elev_gain_m(self):
        elev = self.cleaned_data.get('elev_gain_m')
        if elev is not None and elev > 10000:
            raise forms.ValidationError('Elevation gain must be 10,000 m or less.')
        return elev


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=[(i, f'{i} star{"s" if i > 1 else ""}') for i in range(5, 0, -1)], coerce=int,
    )

    class Meta:
        model = TrailReview
        fields = ('rating', 'review_text')
        widgets = {'review_text': forms.Textarea(attrs={'rows': 4})}

    def clean_review_text(self):
        text = (self.cleaned_data.get('review_text') or '').strip()
        if len(text) > 2000:
            raise forms.ValidationError('Review must be 2000 characters or less.')
        return text


class HazardForm(forms.ModelForm):
    class Meta:
        model = HazardReport
        fields = ('hazard_type', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}

    def clean_description(self):
        desc = _clean_required_text(self.cleaned_data.get('description'), 'Description')
        if len(desc) > 1000:
            raise forms.ValidationError('Description must be 1000 characters or less.')
        return desc
