from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from message.models import Message
from message.forms import MessageForm


class MessageCreateView(LoginRequiredMixin, CreateView):
    """Создание нового получателя (Message).

    Настройки:
    - fields: редактируемые поля формы;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного создания.
    """
    model = Message
    form_class = MessageForm
    template_name = 'message/message_form.html'
    success_url = reverse_lazy('message:messages_list')

    def form_valid(self, form):
        """Автопривязка владельца к текущему пользователю."""
        message = form.save(commit=False)
        message.owner = self.request.user
        message.save()
        return super().form_valid(form)


class MessageListView(ListView):
    """Список получателей.

    Настройки:
    - template_name: шаблон списка;
    - context_object_name: имя списка объектов в контексте.
    """
    model = Message
    template_name = 'message/messages_list.html'
    context_object_name = 'messages'


class MessageDetailView(LoginRequiredMixin, DetailView):
    """Детальная страница получателя.

    Настройки:
    - template_name: шаблон карточки получателя;
    - context_object_name: имя объекта в контексте.
    """
    model = Message
    template_name = 'message/message_detail.html'
    context_object_name = 'message'


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование существующего получателя.

    Настройки:
    - fields: редактируемые поля;
    - template_name: шаблон формы;
    - success_url: перенаправление после успешного сохранения (см. get_success_url()).
    """
    model = Message
    form_class = MessageForm
    template_name = 'message/message_form.html'
    success_url = reverse_lazy('message:messages_list')

    def get_success_url(self):
        """Возвращает URL детальной страницы после успешного сохранения объекта."""
        return reverse_lazy('message:message_detail', args={self.kwargs.get('pk')})


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление получателя.

    Настройки:
    - template_name: шаблон подтверждения удаления;
    - success_url: перенаправление к списку после удаления.
    """
    model = Message
    template_name = 'message/message_confirm_delete.html'
    success_url = reverse_lazy('message:messages_list')

