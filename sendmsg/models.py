from django.db import models


class Recipient(models.Model):
    email = models.EmailField(verbose_name="Email", unique=True, null=False, blank=False)
    full_name = models.CharField(max_length=255, verbose_name="Ф. И. О.")
    comment = models.TextField(verbose_name="Комментарий", help_text="Добавь комментарий", null=False, blank=True)

    class Meta:
        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"
        ordering = ["email", "full_name"]

    def __str__(self):
        return f"{self.full_name}: {self.email}"


class Message(models.Model):
    theme = models.CharField(max_length=255, verbose_name="Тема письма", help_text="Добавь заголовок письма")
    body = models.TextField(verbose_name="Тело письма", help_text="Добавь текст письма", null=True, blank=True)

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.theme


class Mailing(models.Model):
    class Status(models.TextChoices):
        CREATED = "created", "Создана"
        RUNNING = "running", "Запущена"
        COMPLETED = "completed", "Завершена"

    first_send = models.DateTimeField(
        verbose_name="Дата и время первой отправки",
        help_text="Укажи дату и время первой отправки",
        null=True,
        blank=True
    )
    end_send = models.DateTimeField(
        verbose_name="Дата и время окончания отправки",
        help_text="Укажи дату и время окончания отправки",
        null=True,
        blank=True
    )
    message = models.ForeignKey(
        "Message",
        verbose_name="Сообщение",
        help_text="Выберите сообщение для рассылки",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="mailings",
    )
    recipients = models.ManyToManyField(
        "Recipient",
        verbose_name="Получатели",
        help_text="Выбери получателей рассылки",
        related_name="mailings",
        blank=True,
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ["-first_send"]

    def __str__(self):
        return f"Рассылка [{self.get_status_display()}] — {self.first_send or 'не назначено'}"
