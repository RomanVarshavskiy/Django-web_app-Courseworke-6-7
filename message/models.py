
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.core.mail import send_mail

from users.models import CustomUser


class Message(models.Model):
    """Сообщение для рассылки.

    Содержит контент письма:
    - theme: тема письма;
    - body: тело письма (может быть пустым).

    Связи:
    - mailings: обратная связь от Mailing (где используется это сообщение).

    Строковое представление: тема сообщения.
    """
    theme = models.CharField(max_length=255, verbose_name="Тема письма", help_text="Добавьте заголовок письма")
    body = models.TextField(verbose_name="Тело письма", help_text="Добавьте текст письма", null=True, blank=True)

    owner = models.ForeignKey(
        CustomUser,
        verbose_name="Владелец",
        help_text="Укажите владельца сообщения",
        blank=True,
        null=True,
        on_delete=models.CASCADE,
    )

    class Meta:
        """Отображение в админке."""
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        """Возвращает тему сообщения."""
        return self.theme



class SendMessageDemand(models.Model):
    """Отправка сообщений по требованию"""
    pass




