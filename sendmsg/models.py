"""Модели домена рассылок: получатели, сообщения, рассылки и попытки отправки.

Содержит ORM-модели:
- Recipient — контакт с адресом email и произвольным комментарием;
- Message — шаблон письма с темой и телом;
- Mailing — настройка рассылки (сообщение, получатели, окно отправки, статус);
- Attempt — зафиксированная попытка отправки конкретной рассылки с результатом.
"""

from django.db import models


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

    class Meta:
        """Отображение в админке и сортировка по email и Ф. И. О."""
        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"
        ordering = ["email", "full_name"]
        # ordering = ["email", "last_name", "first_name", "patronymic"]

    def __str__(self):
        """Читаемое представление получателя."""
        # return f"{self.last_name} {self.first_name} {self.patronymic}: {self.email}"
        return f"{self.full_name}: {self.email}"


class Message(models.Model):
    """Сообщение для рассылки.

    Содержит контент письма:
    - theme: тема письма;
    - body: тело письма (может быть пустым).

    Связи:
    - mailings: обратная связь от Mailing (где используется это сообщение).

    Строковое представление: тема сообщения.
    """
    theme = models.CharField(max_length=255, verbose_name="Тема письма", help_text="Добавь заголовок письма")
    body = models.TextField(verbose_name="Тело письма", help_text="Добавь текст письма", null=True, blank=True)

    class Meta:
        """Отображение в админке."""
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        """Возвращает тему сообщения."""
        return self.theme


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
        """Отображение в админке и дефолтная сортировка по дате первой отправки (по убыванию)."""
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ["-first_send"]

    def __str__(self):
        """Читаемое представление рассылки со статусом и датой первой отправки."""
        return f"Рассылка [{self.get_status_display()}] — {self.first_send or 'не назначено'}"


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
        SUCCESS = "success", "Успешно"
        FAILURE = "failure", "Не успешно"

    attempted_at = models.DateTimeField(
        verbose_name="Дата и время попытки"
    )
    status = models.CharField(
        verbose_name="Статус",
        max_length=16,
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

    class Meta:
        """Отображение в админке и сортировка по времени попытки (по убыванию)."""
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылки"
        ordering = ["-attempted_at"]

    def __str__(self):
        """Читаемое представление попытки со статусом и временем."""
        return f"Попытка [{self.get_status_display()}] — {self.attempted_at}"
