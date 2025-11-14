from django import forms
from .models import LicenseApplication


class StyledModelForm(forms.ModelForm):
    """Base form to inject Bootstrap classes automatically."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            widget = field.widget
            base_class = widget.attrs.get('class', '')
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = f'form-check-input {base_class}'.strip()
            elif isinstance(widget, forms.FileInput):
                widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()
            else:
                widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()
            if field.required and not isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('required', 'required')


class LicenseApplicationForm(StyledModelForm):
    declaration = forms.BooleanField(
        required=True,
        label='I declare that the information provided is true and correct.',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = LicenseApplication
        fields = (
            'mse_name',
            'owner_name',
            'business_type',
            'business_address',
            'contact_email',
            'contact_phone',
            'udyam_number',
            'document',
            'declaration',
        )
        widgets = {
            'business_address': forms.Textarea(attrs={'rows': 3}),
        }


class LicenseRenewalForm(StyledModelForm):
    class Meta:
        model = LicenseApplication
        fields = ('document', 'remarks')
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }

