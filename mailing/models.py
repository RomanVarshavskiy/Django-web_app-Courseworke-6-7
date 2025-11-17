from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.core.mail import send_mail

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

    def __str__(self):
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
        default=timezone.now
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
    )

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

    def __str__(self):
        """Читаемое представление рассылки со статусом и датой первой отправки."""
        return f"Рассылка [{self.get_status_display()}] — {self.first_send or 'не назначено'}"

    def clean(self):
        if self.first_send and self.end_send:
            if self.end_send <= self.first_send:
                raise ValidationError('Дата окончания отправки должна быть позже даты первой отправки.')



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
    server_response = models.TextField(
        verbose_name="Ответ почтового сервера",
        blank=True,
        help_text="Сырой ответ SMTP/API после попытки отправки"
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
        ordering = ["-attempted_at"]
        indexes = [
            models.Index(fields=["mailing", "recipient", "status"]),
            models.Index(fields=["status", "attempted_at"]),
        ]

    def __str__(self):
        """Читаемое представление попытки со статусом и временем."""
        return f"Попытка [{self.get_status_display()}] — {self.attempted_at}"


class OnDemandSend(models.Model):
    """Ручной запуск рассылки (“отправка по требованию”).

    Позволяет инициировать разовую отправку для выбранной рассылки
    из интерфейса и командной строки.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "В очереди"
        RUNNING = "running", "В процессе"
        SUCCESS = "success", "Успех"
        FAILED = "failed", "Ошибка"

    mailing = models.ForeignKey(
        "Mailing",
        verbose_name="Рассылка",
        on_delete=models.CASCADE,
        related_name="on_demand_runs",
    )
    created_at = models.DateTimeField(
        verbose_name="Создано",
        auto_now_add=True,
    )
    started_at = models.DateTimeField(
        verbose_name="Запущено",
        null=True,
        blank=True,
    )
    finished_at = models.DateTimeField(
        verbose_name="Завершено",
        null=True,
        blank=True,
    )
    status = models.CharField(
        verbose_name="Статус",
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    initiated_by = models.CharField(
        verbose_name="Инициатор",
        max_length=64,
        blank=True,
        help_text="Например: 'ui:<user_id>' или 'cli'",
    )
    note = models.TextField(
        verbose_name="Комментарий",
        blank=True,
        help_text="Опционально: причина или описание запуска",
    )
    error = models.TextField(
        verbose_name="Ошибка",
        blank=True,
        help_text="Текст ошибки при неуспешном запуске",
    )

    class Meta:
        verbose_name = "Ручной запуск рассылки"
        verbose_name_plural = "Ручные запуски рассылок"
        ordering = ["-created_at"]

    def __str__(self):
        return f"OnDemand [{self.get_status_display()}] — mailing #{self.mailing_id} @ {self.created_at:%Y-%m-%d %H:%M}"

    def clean(self):
        # Валидация: у рассылки должны быть сообщение и получатели
        if not self.mailing.message_id:
            raise ValidationError("У выбранной рассылки не задано сообщение.")
        if not self.mailing.recipients.exists():
            raise ValidationError("У выбранной рассылки нет получателей.")

    def mark_started(self, when=None):
        from django.utils import timezone
        self.status = self.Status.RUNNING
        self.started_at = when or timezone.now()
        self.save(update_fields=["status", "started_at"])

    def mark_finished(self, success: bool, error_text: str = "", when=None):
        from django.utils import timezone
        self.status = self.Status.SUCCESS if success else self.Status.FAILED
        self.error = error_text or ""
        self.finished_at = when or timezone.now()
        self.save(update_fields=["status", "error", "finished_at"])

    def trigger(self, sender: str = ""):
        """Точка входа для ручного запуска.
        Здесь вы вызываете свой сервис/таск, который проходит по получателям,
        отправляет письма и пишет Attempt.
        """
        self.initiated_by = sender or (self.initiated_by or "")
        self.full_clean()
        self.save(update_fields=["initiated_by"])
        # Примерный сценарий:
        # - mark_started()
        # - вызвать функцию отправки (синхронно или отдать в очередь)
        # - по результату mark_finished(success=True/False, error_text=...)
        return self