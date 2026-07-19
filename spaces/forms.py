from django import forms
from .models import Space, Testimonial

class SpaceForm(forms.ModelForm):
    class Meta:
        model = Space
        fields = ['name', 'title', 'custom_message', 'accent_color', 'logo']
        widgets = {
            'accent_color': forms.TextInput(attrs={'type': 'color', 'style': 'height: 45px; padding: 4px; cursor: pointer;'}),
            'custom_message': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'logo' and field_name != 'accent_color':
                field.widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': field.label
                })
            elif field_name == 'accent_color':
                field.widget.attrs.update({
                    'class': 'form-control'
                })

class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ['client_name', 'client_email', 'client_title_role', 'client_avatar', 'rating', 'content', 'social_link']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Partagez votre expérience détaillée...'}),
            'rating': forms.HiddenInput(), # Rating will be selected via stars clicking, mapped to hidden input
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name not in ['client_avatar', 'rating']:
                field.widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': field.label
                })
