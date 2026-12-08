from django import forms
from .models import Refuel, Vehicle

class RefuelForm(forms.ModelForm):
    class Meta:
        model = Refuel
        fields = ['date', 'odo', 'quantity', 'cost']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class':'form-control'}),
            'odo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

class VehicleForm(forms.ModelForm):

    year = forms.IntegerField(
        min_value=1800,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1800'})
    )

    class Meta:
        model = Vehicle
        fields = ['model_name', 'vehicle_type', 'year', 'engine_type']
        widgets = {
            'model_name': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'engine_type': forms.Select(attrs={'class': 'form-control'}),
        }