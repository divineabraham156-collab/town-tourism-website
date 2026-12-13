from django import forms

from .models import ContactMessage, EventRSVP


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your Name", "class": "form-control"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email Address", "class": "form-control"}),
            "subject": forms.TextInput(attrs={"placeholder": "Subject", "class": "form-control"}),
            "message": forms.Textarea(attrs={"placeholder": "Your Message", "class": "form-control", "rows": 5}),
        }


class RSVPForm(forms.ModelForm):
    class Meta:
        model = EventRSVP
        fields = ["name", "email", "guests", "notes"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your Name", "class": "form-control"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email Address", "class": "form-control"}),
            "guests": forms.NumberInput(attrs={"placeholder": "Number of Guests", "class": "form-control", "min": 1}),
            "notes": forms.Textarea(attrs={"placeholder": "Any dietary requests or notes", "class": "form-control", "rows": 4}),
        }
