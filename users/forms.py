from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import render

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    phone_number = forms.CharField(max_length=15, required=False,
                                   help_text='Необязательное поле.',
                                   widget=forms.TextInput(attrs={
                                       "class": "form-control",
                                       "placeholder": "Введите ваш номер телефона"
                                   }))
    username = forms.CharField(max_length=50, required=True, widget=forms.TextInput(
        attrs={"class": "form-control", "placeholder": "Имя пользователя"}))
    usable_password = None

    class Meta:
        model = CustomUser
        fields = ("email", "username", "phone_number", "password1", "password2")
        widgets = {
            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Электронная почта"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.label = ""  # скрыть label
        self.fields["password1"].help_text = ""
        self.fields["password1"].widget = forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Пароль"
        })

        self.fields["password2"].help_text = ""
        self.fields["password2"].widget = forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Подтвердите пароль"
        })

class CustomUserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Электронная почта"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Пароль"})
    )

    class Meta:
        model = CustomUser
        fields = ("username", "password1")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.label = ""  # скрыть label
        self.fields["username"].help_text = ""
        self.fields["password"].help_text = ""

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("email", "username", "phone_number", "avatar", "country")
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Электронная почта"}),
            "username": forms.TextInput(attrs={"class": "form-control", "placeholder": "Имя пользователя"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Телефон"}),
            "country": forms.TextInput(attrs={"class": "form-control", "placeholder": "Страна"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.label = ""



#
# class PasswordResetRequestForm(forms.Form):
#     email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Электронная почта"}))
#
# class PasswordResetForm(forms.Form):
#     new_password1 = forms.CharField(
#         widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Новый пароль"})
#     )
#     new_password2 = forms.CharField(
#         widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Подтвердите пароль"})
#     )
#
#     def clean(self):
#         cleaned = super().clean()
#         p1 = cleaned.get("new_password1")
#         p2 = cleaned.get("new_password2")
#         if p1 and p2 and p1 != p2:
#             raise forms.ValidationError("Пароли не совпадают.")
#         return cleaned
#
# class PasswordResetRequestView(View):
#     template_name = "users/password_reset_request.html"
#
#     def get(self, request):
#         form = PasswordResetRequestForm()
#         return render(request, self.template_name, {"form": form})
#
#     def post(self, request):
#         form = PasswordResetRequestForm(request.POST)
#         if form.is_valid():
#             email = form.cleaned_data["email"]
#             try:
#                 user = CustomUser.objects.get(email=email, is_active=True)
#                 token = get_random_string(32)
#                 user.token = token
#                 user.save(update_fields=["token"])
#                 host = request.get_host()
#                 url = f"http://{host}/users/password-reset-confirm/{token}/"
#                 send_mail(
#                     subject="Восстановление пароля",
#                     message=f"Для смены пароля перейдите по ссылке: {url}",
#                     from_email=EMAIL_HOST_USER,
#                     recipient_list=[email],
#                 )
#             except CustomUser.DoesNotExist:
#                 pass  # не раскрываем наличие пользователя
#             messages.success(request, "Если такой email зарегистрирован, мы отправили письмо с инструкциями.")
#             return redirect("users:password_reset_request")
#         return render(request, self.template_name, {"form": form})
#
# class PasswordResetConfirmView(View):
#     template_name = "users/password_reset_confirm.html"
#
#     def get(self, request, token):
#         user = CustomUser.objects.filter(token=token, is_active=True).first()
#         if not user:
#             messages.error(request, "Ссылка недействительна или устарела.")
#             return redirect("users:password_reset_request")
#         form = PasswordResetForm()
#         return render(request, self.template_name, {"form": form})
#
#     def post(self, request, token):
#         user = CustomUser.objects.filter(token=token, is_active=True).first()
#         if not user:
#             messages.error(request, "Ссылка недействительна или устарела.")
#             return redirect("users:password_reset_request")
#         form = PasswordResetForm(request.POST)
#         if form.is_valid():
#             new_password = form.cleaned_data["new_password1"]
#             user.set_password(new_password)
#             user.token = None  # инвалидируем токен
#             user.save(update_fields=["password", "token"])
#             messages.success(request, "Пароль успешно изменён. Войдите с новым паролем.")
#             return redirect("users:login")
#         return render(request, self.template_name, {"form": form})
