from django import forms
from mailing.models import Mailing, Recipient, Attempt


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

class MailingDisableForm(forms.ModelForm):

    class Meta:
        model = Mailing
        fields = ("status",)
        widgets = {
            "status": forms.Select(),
        }

class AttemptForm(forms.ModelForm):

    class Meta:
        model = Attempt
        fields = ["status", "server_response", "mailing", "recipient", "message"]
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"}),
            "server_response": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Ответ почтового сервера"}),
            "mailing": forms.Select(attrs={"class": "form-select"}),
            "recipient": forms.Select(attrs={"class": "form-select"}),
            "message": forms.Select(attrs={"class": "form-select"}),
         }

    def clean(self):
        data = super().clean()
        mailing = data.get("mailing")
        recipient = data.get("recipient")
        message = data.get("message")
        if mailing and recipient and hasattr(mailing, "recipients") and recipient not in mailing.recipients.all():
            self.add_error("recipient", "Этот получатель не входит в выбранную рассылку.")
        if mailing and message and hasattr(mailing, "message") and mailing.message_id != getattr(message, "id", None):
            self.add_error("message", "Выбранное сообщение не связано с этой рассылкой.")
        return data

