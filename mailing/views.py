from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from mailing.forms import RecipientForm, MailingForm
from mailing.models import Recipient, Mailing


class RecipientCreateView(CreateView):
    """Создание нового получателя (Recipient).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Recipient
    form_class = RecipientForm
    template_name = 'recipient/recipient_form.html'
    success_url = reverse_lazy('mailing:recipients_list')


class RecipientListView(ListView):
    """Список получателей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Recipient
    template_name = 'recipient/recipients_list.html'
    context_object_name = 'recipients'


class RecipientDetailView(DetailView):
    """Детальная страница получателя.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """
    model = Recipient
    template_name = 'recipient/recipient_detail.html'
    context_object_name = 'recipient'


class RecipientUpdateView(UpdateView):
    """Редактирование существующего получателя.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """
    model = Recipient
    form_class = RecipientForm
    template_name = 'recipient/recipient_form.html'
    success_url = reverse_lazy('mailing:recipients_list')

    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('mailing:recipient_detail', args=[self.kwargs.get('pk')])


class RecipientDeleteView(DeleteView):
    """Удаление получателя.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Recipient
    template_name = 'recipient/recipient_confirm_delete.html'
    success_url = reverse_lazy('mailing:recipients_list')



class MailingCreateView(CreateView):
    """Создание нового получателя (Mailing).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailings_list')


class MailingListView(ListView):
    """Список рассылок.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Mailing
    template_name = 'mailing/mailings_list.html'
    context_object_name = 'mailings'


class MailingDetailView(DetailView):
    """Детальная страница рассылки.

    Настройки:
    - template_name: шаблон карточки рассылки;
    - context_object_name: имя объекта в контексте.
    """
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'


class MailingUpdateView(UpdateView):
    """Редактирование существующей рассылки.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения.
    """
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailings_list')


    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('mailing:mailing_detail', args=[self.kwargs.get('pk')])


class MailingDeleteView(DeleteView):
    """Удаление рассылки.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailings_list')


def home(request):
    """Главная страница приложения.

    Действия:
        - Передаёт количество всех рассылок.
        - Передаёт количество активных рассылок (со статусом 'Запущена').
        - Передаёт количество уникальных получателей
    """

    total_mailings = Mailing.objects.count()
    active_mailings = Mailing.objects.filter(status=Mailing.Status.RUNNING).count()
    unique_recipients = Recipient.objects.count()

    return render(
        request,
        "home.html",
        {
            "total_mailings": total_mailings,
            "active_mailings": active_mailings,
            "unique_recipients": unique_recipients,
        },
    )

