from django import forms
from .models import Regulation

class RegulationForm(forms.ModelForm):
    class Meta:
        model = Regulation
        fields = [
            'title', 'short', 'type', 'description', 
            'action_required',
            'region', 'country', 
            'effective_date', 
            'last_legal_update', 
            'responsible_person', 'url', 
            'is_active', 
            'is_relevant', 
            'implementation_status'
        ]
        
        widgets = {
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'last_legal_update': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            
            'action_required': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Describe the steps required for implementation...'
            }),
            
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'short': forms.TextInput(attrs={'class': 'form-control'}),
            'type': forms.TextInput(attrs={'class': 'form-control'}),
            'responsible_person': forms.TextInput(attrs={'class': 'form-control'}),
            'url': forms.URLInput(attrs={'class': 'form-control'}),
            
            'region': forms.Select(attrs={'class': 'form-select'}),
            'country': forms.Select(attrs={'class': 'form-select'}),
            'implementation_status': forms.Select(attrs={'class': 'form-select'}),
            
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_relevant': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }