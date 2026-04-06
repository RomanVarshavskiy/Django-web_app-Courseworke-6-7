import logging
from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import QuerySet
from django.http import HttpResponseForbidden, HttpResponse, HttpRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from mailing.forms import MailingForm, RecipientForm
from mailing.models import Attempt, Mailing, Recipient
from mailing.services import get_recipients_from_cache, send_mailing
from mixins import OwnerCreateMixin, OwnerQuerysetMixin, OwnerRequiredMixin

logger = logging.getLogger(__name__)


class RecipientCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    """Создание нового получателя (Recipient).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """

    model = Recipient
    form_class = RecipientForm
    template_name = "recipient/recipient_form.html"
    success_url = reverse_lazy("mailing:recipients_list")


class RecipientListView(LoginRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, ListView):
    """Список получателей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """

    model = Recipient
    template_name = "recipient/recipients_list.html"
    context_object_name = "recipients"

    def get_queryset(self) -> QuerySet[Recipient]:
        """
        Возвращает queryset получателей, доступных текущему пользователю.

        - Суперпользователь и пользователи из группы «Manager» видят всех получателей.
        - Остальные пользователи могут просматривать только объекты, принадлежащие им (owner=user).
        """
        qs = get_recipients_from_cache()
        user = self.request.user
        # суперюзер и менеджер видят всех
        if user.is_superuser or user.groups.filter(name="Manager").exists():
            return qs
        # остальные — только свои
        return qs.filter(owner=user)


class RecipientDetailView(LoginRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, DetailView):
    """Детальная страница получателя.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """

    model = Recipient
    template_name = "recipient/recipient_detail.html"
    context_object_name = "recipient"


class RecipientUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, UpdateView):
    """Редактирование существующего получателя.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """

    model = Recipient
    form_class = RecipientForm
    template_name = "recipient/recipient_form.html"
    success_url = reverse_lazy("mailing:recipients_list")
    permission_required = "mailing.change_recipient"

    def get_success_url(self) -> str:
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy("mailing:recipient_detail", args=[self.kwargs.get("pk")])


class RecipientDeleteView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, DeleteView):
    """Удаление получателя.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """

    model = Recipient
    template_name = "recipient/recipient_confirm_delete.html"
    success_url = reverse_lazy("mailing:recipients_list")
    permission_required = "mailing.delete_recipient"


class MailingCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    """Создание новой рассылки (Mailing).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """

    model = Mailing
    form_class = MailingForm
    template_name = "mailing/mailing_form.html"
    success_url = reverse_lazy("mailing:mailings_list")
    # success_url = reverse_lazy('mailing:mailing_detail')


class MailingListView(LoginRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, ListView):
    """Список рассылок.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """

    model = Mailing
    template_name = "mailing/mailings_list.html"
    context_object_name = "mailings"
    # permission_required = 'mailing.view_mailing'


class MailingDetailView(LoginRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, DetailView):
    """Детальная страница рассылки.

    Настройки:
    - template_name: шаблон карточки рассылки;
    - context_object_name: имя объекта в контексте.
    """

    model = Mailing
    template_name = "mailing/mailing_detail.html"
    context_object_name = "mailing"


class MailingUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, UpdateView):
    """Редактирование существующей рассылки.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения.
    """

    model = Mailing
    form_class = MailingForm
    template_name = "mailing/mailing_form.html"
    success_url = reverse_lazy("mailing:mailings_list")
    permission_required = "mailing.change_mailing"

    def get_success_url(self) -> str:
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy("mailing:mailing_detail", args=[self.kwargs.get("pk")])


class MailingDeleteView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, DeleteView):
    """Удаление рассылки.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """

    model = Mailing
    template_name = "mailing/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailing:mailings_list")
    permission_required = "mailing.delete_mailing"


class MailingDisableView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Действие «отключить рассылку»: переводим в статус COMPLETED."""

    model = Mailing
    fields = []
    permission_required = "mailing.can_disable_mailing"
    success_url = reverse_lazy("mailing:mailings_list")

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """Обрабатывает запрос на отключение рассылки."""
        mailing = self.get_object()

        mailing.status = Mailing.Status.COMPLETED
        mailing.end_send = timezone.now()
        mailing.save(update_fields=["status", "end_send"])

        return redirect("mailing:mailings_list")


class MailingEnableView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Действие «включить рассылку»: переводим в статус CREATED."""

    model = Mailing
    fields = []
    permission_required = "mailing.can_enable_mailing"
    success_url = reverse_lazy("mailing:mailings_list")

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """Обрабатывает запрос на включение рассылки."""
        mailing = self.get_object()

        mailing.status = Mailing.Status.CREATED
        mailing.save(update_fields=["status"])

        return redirect("mailing:mailings_list")


class MailingSendView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Ручной запуск рассылки из приложения + переводим в статус RUNNING."""

    permission_required = "mailing.can_send_mailing"

    def post(self, request: HttpRequest, pk) -> HttpResponse:
        """Обрабатывает запрос на ручной запуск рассылки."""
        mailing = get_object_or_404(Mailing, pk=pk)
        if not (request.user.is_superuser or mailing.owner_id == request.user.id):
            logger.warning(f"Пользователь {request.user} попытался запустить чужую рассылку {pk}")
            return HttpResponseForbidden("Недостаточно прав")

        logger.info(f"Пользователь {request.user} инициировал ручную отправку рассылки {pk}")

        try:
            success_flag, error_text = send_mailing(mailing, Attempt.Source.WEB)

            if success_flag:
                messages.success(request, "Рассылка отправлена.")
            else:
                messages.error(request, f"Отправка выполнена с ошибками: {error_text}")
        except Exception as e:
            logger.exception(f"Критическая ошибка при запуске рассылки {pk} пользователем {request.user}")
            messages.error(request, f"Не удалось запустить рассылку: {e}")

        return redirect(reverse("mailing:mailings_list"))


class AttemptListView(LoginRequiredMixin, ListView):
    """Список попыток рассылок.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """

    model = Attempt
    template_name = "attempt/attempts_list.html"
    context_object_name = "attempts"

    def get_queryset(self) -> QuerySet[Any]:
        """
        Возвращает выборку объектов Attempt с учётом прав доступа пользователя.

        Логика доступа:
        - Суперпользователь видит все попытки.
        - Пользователь из группы «Manager» не видит никаких записей.
        - Обычный пользователь видит только попытки, связанные
          с рассылками, владельцем которых он является.

        Также предварительно подгружаются связанные объекты:
        `mailing`, `recipient`, `message`.
        """
        qs = Attempt.objects.select_related("mailing", "recipient", "message")
        user = self.request.user

        if user.is_superuser:
            return qs

        if user.groups.filter(name="Manager").exists():
            return qs.none()

        # обычные пользователи видят только свои попытки (по рассылкам, которыми владеют)
        return qs.filter(mailing__owner=user)


class AttemptDetailView(LoginRequiredMixin, DetailView):
    """Детальная страница попыток рассылок.

    Настройки:
    - template_name: шаблон карточки рассылки;
    - context_object_name: имя объекта в контексте.
    """

    model = Attempt
    template_name = "attempt/attempt_detail.html"
    context_object_name = "attempt"

    def get_queryset(self)-> QuerySet[Any]:
        """Возвращает выборку объектов с учётом прав пользователя.
        Логика доступа:
        - Суперпользователь видит все записи.
        - Пользователь из группы «Manager» не видит ничего.
        - Обычный пользователь видит только попытки, относящиеся
          к рассылкам, владельцем которых он является.
        Также предварительно подгружаются связанные объекты:
        `mailing`, `recipient`, `message`.
        """
        qs = super().get_queryset().select_related("mailing", "recipient", "message")
        user = self.request.user

        if user.is_superuser:
            return qs

        if user.groups.filter(name="Manager").exists():
            return qs.none()

        # обычные пользователи видят только свои попытки (по рассылкам, которыми владеют)
        return qs.filter(mailing__owner=user)


def home(request) -> HttpResponse:
    """Главная страница приложения.

    Действия:
        - Передаёт количество всех рассылок.
        - Передаёт количество активных рассылок (со статусом 'Запущена').
        - Передаёт количество уникальных получателей
    """

    total_mailings = Mailing.objects.count()
    active_mailings = Mailing.objects.filter(status=Mailing.Status.RUNNING).count()
    unique_recipients = Recipient.objects.count()

    # Агрегаты по попыткам для текущего пользователя (если аутентифицирован и есть поле owner у Mailing)
    user_success_attempts = 0
    user_failed_attempts = 0
    user_total_sent_messages = 0
    user_mailings_count = 0
    user_active_mailings = 0
    user_unique_recipients = 0
    is_admin_or_manager = False
    if request.user.is_authenticated:
        # суперюзер и менеджер видят всех
        is_admin_or_manager = request.user.is_superuser or request.user.groups.filter(name="Manager").exists()

        # Все рассылки пользователя
        user_mailings = Mailing.objects.filter(owner=request.user)
        user_mailings_count = user_mailings.count()

        # Активные рассылки пользователя
        user_active_mailings = user_mailings.filter(status=Mailing.Status.RUNNING).count()

        # Уникальные получатели в его активных рассылках
        user_unique_recipients = (
            Recipient.objects.filter(
                mailings__owner=request.user,
                mailings__status=Mailing.Status.RUNNING,
            )
            .distinct()
            .count()
        )

        # Попытки отправки по его рассылкам
        user_attempts = Attempt.objects.filter(mailing__in=user_mailings)
        user_success_attempts = user_attempts.filter(status=Attempt.Status.SUCCESS).count()
        user_failed_attempts = user_attempts.filter(status=Attempt.Status.UNSUCCESS).count()
        user_total_sent_messages = user_success_attempts

    return render(
        request,
        "home.html",
        {
            "total_mailings": total_mailings,
            "active_mailings": active_mailings,
            "unique_recipients": unique_recipients,
            "user_success_attempts": user_success_attempts,
            "user_failed_attempts": user_failed_attempts,
            "user_total_sent_messages": user_total_sent_messages,
            "user_mailings_count": user_mailings_count,
            "user_active_mailings": user_active_mailings,
            "user_unique_recipients": user_unique_recipients,
            "is_admin_or_manager": is_admin_or_manager,
        },
    )
