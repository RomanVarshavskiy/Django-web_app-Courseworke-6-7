from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from sendmsg.models import Recipient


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

