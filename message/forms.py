from django import forms
from message.models import Message


class MessageForm(forms.ModelForm):


    class Meta:
        model = Message
        fields = ["theme", "body"]
        widgets = {
            "theme": forms.TextInput(attrs={"class": "form-control", "placeholder": "Тема письма"}),
            "body": forms.TextInput(attrs={"class": "form-control", "placeholder": "Текст письма"}),
         }
