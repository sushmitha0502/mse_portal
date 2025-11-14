from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            base_class = widget.attrs.get('class', '')
            widget.attrs['class'] = f'form-control form-control-lg {base_class}'.strip()
        self.fields['message'].widget.attrs.setdefault('rows', 4)

    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'subject', 'message')

