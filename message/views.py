from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from mixins import OwnerCreateMixin, OwnerRequiredMixin, OwnerQuerysetMixin
from message.models import Message
from message.forms import MessageForm


class MessageCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    """Создание нового сообщения (Message).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Message
    form_class = MessageForm
    template_name = 'message/message_form.html'
    success_url = reverse_lazy('message:messages_list')


class MessageListView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, ListView):
    """Список сообщений.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Message
    template_name = 'message/messages_list.html'
    context_object_name = 'object_list'
    permission_required = 'message.view_message'


class MessageDetailView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, OwnerQuerysetMixin, DetailView):
    """Детальная страница сообщения.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """
    model = Message
    template_name = 'message/message_detail.html'
    context_object_name = 'message'
    permission_required = 'message.view_message'


class MessageUpdateView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, UpdateView):
    """Редактирование существующего сообщения.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """
    model = Message
    form_class = MessageForm
    template_name = 'message/message_form.html'
    success_url = reverse_lazy('message:messages_list')
    permission_required = 'message.change_message'

    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('message:message_detail', args=[self.kwargs.get('pk')])


class MessageDeleteView(LoginRequiredMixin, PermissionRequiredMixin, OwnerRequiredMixin, DeleteView):
    """Удаление сообщения.
    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Message
    template_name = 'message/message_confirm_delete.html'
    success_url = reverse_lazy('message:messages_list')
    permission_required = 'message.delete_message'
