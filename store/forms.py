from django import forms

from .models import Order


def normalise_phone(phone):
    """An Egyptian mobile number as 11 digits starting 01, or "" when it is not one."""
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    if digits.startswith("0020"):
        digits = digits[4:]
    if digits.startswith("20") and len(digits) == 12:
        digits = "0" + digits[2:]
    return digits if len(digits) == 11 and digits.startswith("01") else ""


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "phone", "email", "city", "address", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name", "autocomplete": "name"}),
            "phone": forms.TextInput(
                attrs={"placeholder": "01xxxxxxxxx", "inputmode": "tel", "autocomplete": "tel"}
            ),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com (optional)"}),
            "city": forms.TextInput(attrs={"placeholder": "City / governorate"}),
            "address": forms.Textarea(
                attrs={"placeholder": "Street, building, floor, apartment, landmark", "rows": 3}
            ),
            "notes": forms.Textarea(
                attrs={"placeholder": "Anything the courier should know (optional)", "rows": 2}
            ),
        }
        labels = {
            "full_name": "Full name",
            "phone": "Mobile number",
            "email": "Email",
            "city": "City",
            "address": "Address",
            "notes": "Order notes",
        }

    def clean_phone(self):
        digits = normalise_phone(self.cleaned_data["phone"])
        if not digits:
            raise forms.ValidationError("Enter a mobile number like 01012345678.")
        return digits

    def clean_full_name(self):
        name = self.cleaned_data["full_name"].strip()
        if len(name) < 3:
            raise forms.ValidationError("Please write your full name.")
        return name
