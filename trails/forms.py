from django import forms

from .models import HazardReport, Trail, TrailReview


class TrailForm(forms.ModelForm):
    class Meta:
        model = Trail
        fields = (
            'name', 'location_name', 'difficulty_level', 'length_km',
            'elev_gain_m', 'status', 'transport_guide',
        )
        widgets = {'transport_guide': forms.Textarea(attrs={'rows': 5})}
        error_messages = {'name': {'unique': 'A trail with this name already exists.'}}


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=[(i, f'{i} star{"s" if i > 1 else ""}') for i in range(5, 0, -1)], coerce=int,
    )

    class Meta:
        model = TrailReview
        fields = ('rating', 'review_text')
        widgets = {'review_text': forms.Textarea(attrs={'rows': 4})}


class HazardForm(forms.ModelForm):
    class Meta:
        model = HazardReport
        fields = ('hazard_type', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}
