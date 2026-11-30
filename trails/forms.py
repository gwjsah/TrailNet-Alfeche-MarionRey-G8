from django import forms

from .models import Trail


class TrailForm(forms.ModelForm):
    class Meta:
        model = Trail
        fields = (
            'name', 'location_name', 'difficulty_level', 'length_km',
            'elev_gain_m', 'status', 'transport_guide',
        )
        widgets = {'transport_guide': forms.Textarea(attrs={'rows': 5})}
        error_messages = {'name': {'unique': 'A trail with this name already exists.'}}
