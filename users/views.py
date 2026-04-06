import logging
import secrets

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.http import HttpResponseForbidden, HttpResponse, HttpRequest
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from config.settings import EMAIL_HOST_USER

from .forms import CustomUserCreationForm, ProfileUpdateForm
from .models import CustomUser

logger = logging.getLogger(__name__)


class RegisterView(CreateView):
    model = CustomUser
    form_class = CustomUserCreationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()
        # Добавляем пользователя в группу "User"
        group, _ = Group.objects.get_or_create(name="Users")
        user.groups.add(group)
        host = self.request.get_host()
        url = f"http://{host}/users/email-confirm/{token}/"
        try:
            send_mail(
                subject="Подтверждение почты",
                message=f"Для завершения регистрации, перейдите по ссылке {url}",
                from_email=EMAIL_HOST_USER,
                recipient_list=[user.email],
            )
            logger.info(f"Зарегистрирован новый пользователь {user.email}. Письмо подтверждения отправлено.")
        except Exception as e:
            logger.error(f"Ошибка отправки письма подтверждения пользователю {user.email}: {e}")
        return super().form_valid(form)


def email_verification(request, token):
    user = get_object_or_404(CustomUser, token=token)
    user.is_active = True
    user.save()
    logger.info(f"Пользователь {user.email} подтвердил email и активирован.")
    return redirect(reverse("users:login"))


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = "users/profile_edit.html"

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse_lazy("users:profile_edit")


class CustomUserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Список пользователей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """

    model = CustomUser
    template_name = "users/users_list.html"
    context_object_name = "users"
    permission_required = "users.view_customuser"


class BlockUserView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Для блокировки пользователя (ставим is_active=False)."""

    model = CustomUser
    fields = []  # форма не нужна, действие — флаг
    permission_required = "users.can_block_users"
    success_url = reverse_lazy("users:users_list")

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        user_to_block = self.get_object()

        # запрет блокировки себя и суперпользователей
        if user_to_block == request.user or user_to_block.is_superuser:
            return HttpResponseForbidden("Нельзя блокировать этого пользователя.")

        if not user_to_block.is_active:
            return redirect("users:users_list")

        user_to_block.is_active = False
        user_to_block.save(update_fields=["is_active"])
        return redirect("users:users_list")


class UnblockUserView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Для разблокировки пользователя (ставим is_active=True)."""

    model = CustomUser
    fields = []
    permission_required = "users.can_unblock_users"
    success_url = reverse_lazy("users:users_list")

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        user_to_unblock = self.get_object()

        user_to_unblock.is_active = True
        user_to_unblock.save(update_fields=["is_active"])
        return redirect("users:users_list")
