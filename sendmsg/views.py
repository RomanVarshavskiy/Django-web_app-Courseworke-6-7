from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from sendmsg.models import Recipient, Message, Mailing
from sendmsg.forms import MailingForm


class RecipientCreateView(CreateView):
    """Создание нового получателя (Recipient).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Recipient
    fields = ['email', 'full_name', 'comment']
    template_name = 'sendmsg/recipient/recipient_form.html'
    success_url = reverse_lazy('sendmsg:recipients_list')


class RecipientListView(ListView):
    """Список получателей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Recipient
    template_name = 'sendmsg/recipient/recipients_list.html'
    context_object_name = 'recipients'


class RecipientDetailView(DetailView):
    """Детальная страница получателя.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """
    model = Recipient
    template_name = 'sendmsg/recipient/recipient_detail.html'
    context_object_name = 'recipient'


class RecipientUpdateView(UpdateView):
    """Редактирование существующего получателя.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """
    model = Recipient
    fields = ['email', 'full_name', 'comment']
    template_name = 'sendmsg/recipient/recipient_form.html'
    success_url = reverse_lazy('sendmsg:recipients_list')

    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('sendmsg:recipient_detail', args={self.kwargs.get('pk')})


class RecipientDeleteView(DeleteView):
    """Удаление получателя.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Recipient
    template_name = 'sendmsg/recipient/recipient_confirm_delete.html'
    success_url = reverse_lazy('sendmsg:recipients_list')


class MessageCreateView(CreateView):
    """Создание нового получателя (Message).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Message
    fields = ['theme', 'body']
    template_name = 'sendmsg/message/message_form.html'
    success_url = reverse_lazy('sendmsg:messages_list')


class MessageListView(ListView):
    """Список получателей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Message
    template_name = 'sendmsg/message/messages_list.html'
    context_object_name = 'messages'


class MessageDetailView(DetailView):
    """Детальная страница получателя.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """
    model = Message
    template_name = 'sendmsg/message/message_detail.html'
    context_object_name = 'message'


class MessageUpdateView(UpdateView):
    """Редактирование существующего получателя.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """
    model = Message
    fields = ['theme', 'body']
    template_name = 'sendmsg/message/message_form.html'
    success_url = reverse_lazy('sendmsg:messages_list')

    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('sendmsg:message_detail', args={self.kwargs.get('pk')})


class MessageDeleteView(DeleteView):
    """Удаление получателя.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Message
    template_name = 'sendmsg/message/message_confirm_delete.html'
    success_url = reverse_lazy('sendmsg:messages_list')


class MailingCreateView(CreateView):
    """Создание нового получателя (Mailing).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Mailing
    form_class = MailingForm
    template_name = 'sendmsg/mailing/mailing_form.html'
    success_url = reverse_lazy('sendmsg:mailings_list')


class MailingListView(ListView):
    """Список рассылок.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Mailing
    template_name = 'sendmsg/mailing/mailings_list.html'
    context_object_name = 'mailings'


class MailingDetailView(DetailView):
    """Детальная страница рассылки.

    Настройки:
    - template_name: шаблон карточки рассылки;
    - context_object_name: имя объекта в контексте.
    """
    model = Mailing
    template_name = 'sendmsg/mailing/mailing_detail.html'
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
    template_name = 'sendmsg/mailing/mailing_form.html'
    success_url = reverse_lazy('sendmsg:mailings_list')


def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('sendmsg:mailing_detail', args={self.kwargs.get('pk')})


class MailingDeleteView(DeleteView):
    """Удаление рассылки.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Mailing
    template_name = 'sendmsg/mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('sendmsg:mailings_list')

