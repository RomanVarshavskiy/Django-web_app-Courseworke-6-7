from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Email")

    phone_number = PhoneNumberField(verbose_name="Телефон", blank=True, null=True, help_text="Введите номер телефона")
    avatar = models.ImageField(
        upload_to="users/avatars", verbose_name="Аватар", blank=True, null=True, help_text="Загрузите свой аватар"
    )
    country = models.CharField(verbose_name="Страна", blank=True, null=True, help_text="Укажите свою страну")

    token = models.CharField(max_length=100, verbose_name="Token", blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        "username",
    ]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        permissions = [
            ("can_block_users", "Может блокировать пользователей сервиса"),
            ("can_unblock_users", "Может разблокировать пользователей сервиса"),
        ]

    def __str__(self) -> str:
        return self.email
