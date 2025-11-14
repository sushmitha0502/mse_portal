from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    mse_name = forms.CharField(max_length=255)
    registration_number = forms.CharField(max_length=50)
    contact_number = forms.CharField(max_length=20)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'mse_name', 'registration_number', 'contact_number')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            base_class = widget.attrs.get('class', '')
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = f'form-check-input {base_class}'.strip()
            else:
                widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()


class StyledAuthenticationForm(AuthenticationForm):
    """Custom authentication form with Bootstrap styling."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            base_class = widget.attrs.get('class', '')
            widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('mse_name', 'registration_number', 'contact_number', 'address', 'city', 'state', 'pincode')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            base_class = widget.attrs.get('class', '')
            widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()
        if 'address' in self.fields:
            self.fields['address'].widget.attrs.setdefault('rows', 3)


