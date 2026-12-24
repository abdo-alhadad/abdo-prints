import re

from django import forms

from .models import Order

# A mobile number can arrive with Arabic-Indic digits, spaces or +20 in front.
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
MOBILE_PREFIXES = ("010", "011", "012", "015")

REQUIRED_MESSAGES = {
    "full_name": "Write the name the courier should ask for.",
    "phone": "Write the mobile number the courier should call.",
    "city": "Write your city or governorate.",
    "address": "Write the street, building and floor so the courier can find you.",
}


def normalise_phone(phone):
    """An Egyptian mobile number as 11 digits starting 01, or "" when it is not one."""
    digits = "".join(ch for ch in (phone or "").translate(ARABIC_DIGITS) if ch.isdigit())
    if digits.startswith("0020"):
        digits = digits[4:]
    if digits.startswith("20") and len(digits) == 12:
        digits = "0" + digits[2:]
    if len(digits) != 11 or not digits.startswith("01"):
        return ""
    return digits if digits[:3] in MOBILE_PREFIXES else ""


def tidy(text):
    """One line of text with its extra spaces removed."""
    return re.sub(r"\s+", " ", (text or "").strip())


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
        error_messages = {
            "email": {"invalid": "That email address does not look right. Leave it empty if you have none."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, message in REQUIRED_MESSAGES.items():
            self.fields[name].error_messages["required"] = message

    def clean_phone(self):
        digits = normalise_phone(self.cleaned_data["phone"])
        if not digits:
            raise forms.ValidationError("Enter an Egyptian mobile number, like 01012345678.")
        return digits

    def clean_full_name(self):
        name = tidy(self.cleaned_data["full_name"])
        if len(name) < 3:
            raise forms.ValidationError("Write your full name.")
        if len(name.split()) < 2:
            raise forms.ValidationError("Write your first and last name, like Abdelrahman Al-Hadad.")
        return name

    def clean_city(self):
        city = tidy(self.cleaned_data["city"])
        if len(city) < 2:
            raise forms.ValidationError("Write your city or governorate.")
        return city

    def clean_address(self):
        address = tidy(self.cleaned_data["address"])
        if len(address) < 10:
            raise forms.ValidationError(
                "Add the street, building and floor so the courier can find you."
            )
        return address
