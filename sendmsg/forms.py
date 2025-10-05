from django import forms
from sendmsg.models import Mailing, Recipient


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
            # Небольшой бонус: удобные виджеты
            "status": forms.Select(),
            "first_send": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_send": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
