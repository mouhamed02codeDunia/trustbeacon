from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse e-mail", 
                             widget=forms.EmailInput(attrs={'placeholder': 'jean.dupont@example.com', 'class': 'form-control'}))
    
    class Meta:
        model = User
        fields = ('username', 'email')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply form-control CSS class to all inputs
        for field in self.fields:
            if field != 'email':
                self.fields[field].widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': self.fields[field].label
                })
