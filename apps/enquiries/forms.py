from django import forms

from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    """Contact form with a honeypot field to deter simple bots."""

    # Real users never see this; bots that fill every input get rejected.
    company = forms.CharField(required=False, widget=forms.HiddenInput, label="")

    class Meta:
        model = Enquiry
        fields = ["name", "email", "phone", "service", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Your name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "+254 700 000000"}),
            "service": forms.TextInput(attrs={"placeholder": "What do you need help with?"}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "Tell us a bit more…"}),
        }

    def clean_company(self):
        if self.cleaned_data.get("company"):
            raise forms.ValidationError("Spam detected.")
        return ""
