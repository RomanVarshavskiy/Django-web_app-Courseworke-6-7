from django import forms
from mailing.models import Mailing, Recipient


class RecipientForm(forms.ModelForm):

    class Meta:
        model = Recipient
        fields = ["email", "full_name", "comment"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Электронная почта"}),
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ф. И. О."}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Комментарий"}),
        }


class MailingForm(forms.ModelForm):
    recipients = forms.ModelMultipleChoiceField(
        label="Получатели",
        help_text="Выберите одного или нескольких получателей",
        queryset=Recipient.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={
            "size": 10,
            "class": "form-select",
        }),
    )

    class Meta:
        model = Mailing
        fields = ["message", "recipients", "status", "first_send", "end_send"]
        widgets = {
            "status": forms.Select(),
            "first_send": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_send": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
