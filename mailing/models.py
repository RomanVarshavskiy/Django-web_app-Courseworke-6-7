from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from users.models import CustomUser


class Recipient(models.Model):
    """Получатель рассылки.

    Описывает контактную информацию:
    - email: уникальный адрес получателя;
    - full_name: Ф. И. О. (для персонализации писем);
    - comment: произвольная заметка о получателе.

    Связи:
    - mailings: многие-ко-многим к Mailing (в каких рассылках участвует контакт).

    Строковое представление: '<Ф. И. О.>: <email>'.
    """

    email = models.EmailField(verbose_name="Email", unique=True, null=False, blank=False)
    full_name = models.CharField(max_length=255, verbose_name="Ф. И. О.")
    comment = models.TextField(verbose_name="Комментарий", help_text="Добавь комментарий", null=False, blank=True)

    owner = models.ForeignKey(
        CustomUser,
        verbose_name="Владелец",
        help_text="Укажите владельца получателя рассылки",
        blank=True,
        null=True,
        on_delete=models.CASCADE,
    )

    class Meta:
        """Отображение в админке и сортировка по email и Ф. И. О."""

        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"
        ordering = ["email", "full_name"]

    def __str__(self) -> str:
        """Читаемое представление получателя."""
        return f"{self.full_name}: {self.email}"


class Mailing(models.Model):
    """Рассылка.

    Описывает отправку сообщения группе получателей в заданный период.

    Поля:
    - first_send: дата/время первой отправки (может быть не задана);
    - end_send: дата/время окончания окна отправки (может быть не задана);
    - message: ссылка на Message (что отправляем);
    - recipients: список Recipient (кому отправляем).

    Связи:
    - attempts: связанные Attempt — история попыток отправки.

    Строковое представление: 'Рассылка [<статус>] — <дата/время или "не назначено">'.
    """

    class Status(models.TextChoices):
        """Статусы жизненного цикла рассылки."""

        CREATED = "Создана"
        RUNNING = "Запущена"
        COMPLETED = "Завершена"

    status = models.CharField(
        verbose_name="Статус",
        max_length=16,
        choices=Status.choices,
        default=Status.CREATED,
    )

    first_send = models.DateTimeField(
        verbose_name="Дата и время первой отправки",
        help_text="Укажи дату и время первой отправки",
        null=True,
        blank=True,
        default=timezone.now,
    )
    end_send = models.DateTimeField(
        verbose_name="Дата и время окончания отправки",
        help_text="Укажи дату и время окончания отправки",
        null=True,
        blank=True,
    )
    message = models.ForeignKey(
        "message.Message",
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
        help_text="Выберите получателей рассылки",
        related_name="mailings",
        blank=True,
    )   # type: ignore

    owner = models.ForeignKey(
        CustomUser,
        verbose_name="Владелец",
        help_text="Укажите владельца рассылки",
        blank=True,
        null=True,
        on_delete=models.CASCADE,
    )

    class Meta:
        """Отображение в админке и дефолтная сортировка по дате первой отправки (по убыванию)."""

        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ["-first_send"]
        permissions = [
            ("can_disable_mailing", "Может отключать рассылку"),
            ("can_enable_mailing", "Может включать рассылку"),
            ("can_send_mailing", "Может отправлять рассылку"),
        ]

    def __str__(self) -> str:
        """Читаемое представление рассылки со статусом и датой первой отправки."""
        local_time = timezone.localtime(self.first_send)
        return f"Рассылка [{self.get_status_display()}] — {local_time:%d-%m-%Y %H:%M}"

    def clean(self)-> None:
        """
        Выполняет валидацию полей модели перед сохранением.

        Проверяет, что дата окончания отправки позже даты первой отправки.
        Если условие нарушено — выбрасывает исключение ValidationError.

        Raises:
            ValidationError: Если `end_send` меньше или равна `first_send`.
        """
        if self.first_send and self.end_send:
            if self.end_send <= self.first_send:
                raise ValidationError("Дата окончания отправки должна быть позже даты первой отправки.")


class Attempt(models.Model):
    """Попытка отправки в рамках рассылки.

    Фиксирует факт и результат конкретной попытки отправки.

    Поля:
    - attempted_at: время, когда выполнялась попытка;
    - status: результат (успешно/не успешно);
    - server_response: сырой ответ почтового сервера или API;
    - mailing: ссылка на родительскую Mailing.

    Строковое представление: 'Попытка [<статус>] — <время>'.
    """

    class Status(models.TextChoices):
        """Статусы результата попытки."""

        SUCCESS = "УСПЕШНО"
        UNSUCCESS = "ПРОВАЛЬНО"

    class Source(models.TextChoices):
        """Способ запуска рассылки."""

        WEB = "Интерфейс"
        CONSOLE = "Терминал"

    attempted_at = models.DateTimeField(
        verbose_name="Дата и время попытки",
        auto_now_add=True,
        db_index=True,
    )
    status = models.CharField(
        verbose_name="Статус",
        max_length=10,
        choices=Status.choices,
        default=Status.SUCCESS,
    )
    source = models.CharField(
        verbose_name="Источник запуска",
        max_length=20,
        choices=Source.choices,
        default=Source.WEB,
    )
    server_response = models.TextField(
        verbose_name="Ответ почтового сервера", blank=True, help_text="Сырой ответ SMTP/API после попытки отправки"
    )
    mailing = models.ForeignKey(
        "Mailing",
        verbose_name="Рассылка",
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    recipient = models.ForeignKey(
        "Recipient",
        verbose_name="Получатель",
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    message = models.ForeignKey(
        "message.Message",
        verbose_name="Сообщение",
        on_delete=models.CASCADE,
        related_name="attempts",
    )

    class Meta:
        """Отображение в админке и сортировка по времени попытки (по убыванию)."""

        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылки"
        ordering = ["-attempted_at", "status"]
        indexes = [
            models.Index(fields=["mailing", "recipient", "status"]),
            models.Index(fields=["status", "attempted_at"]),
        ]

    def __str__(self) -> str:
        """Читаемое представление попытки со статусом и временем."""
        local_time = timezone.localtime(self.attempted_at)
        return f"Попытка [{self.get_status_display()}] — {local_time:%d-%m-%Y %H:%M}"
