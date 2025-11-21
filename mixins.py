from typing import Any

from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpResponseForbidden, HttpRequest, HttpResponse
from django.views.generic import ListView


class OwnerRequiredMixin:
    """Предоставляет доступ к объекту только его владельцу, суперпользователю
    или пользователю из группы «Manager».

    Миксин проверяет владельца объекта в методе `dispatch`. Для списочных
    представлений (ListView) проверка по объекту не выполняется.
    """

    def dispatch(self,  request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Обрабатывает входящий запрос и выполняет проверку прав доступа.
        Разрешает доступ, если:
        - пользователь является суперпользователем;
        - пользователь входит в группу «Manager»;
        - пользователь является владельцем объекта (`obj.owner_id` совпадает с `user.id`).

        Для списочных представлений (ListView) проверка владельца пропускается.
        """

        if isinstance(self, ListView):
            return super().dispatch(request, *args, **kwargs) # type: ignore

        obj = self.get_object()
        user = request.user

        if user.is_superuser or user.groups.filter(name='Manager').exists():
            return super().dispatch(request, *args, **kwargs) # type: ignore

        if getattr(obj, "owner_id", None) != user.id:
            return HttpResponseForbidden("Доступ запрещён.")
        return super().dispatch(request, *args, **kwargs) # type: ignore

    def handle_no_permission(self)-> HttpResponseForbidden:
        """Возвращает HTTP 403 при недостатке прав вместо стандартного редиректа."""

        return HttpResponseForbidden("Недостаточно прав")


class OwnerQuerysetMixin:
    """
    Для List/Detail базовый queryset:
    - суперпользователь: все;
    - группа 'Manager': все (только просмотр);
    - иначе: только свои объекты.
    """

    def get_queryset(self) -> QuerySet[Any]:
        """Ограничим базовый queryset владельцем для безопасности (кроме суперпользователя)."""
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.groups.filter(name="Manager").exists():
            return qs
        return qs.filter(owner=user)


class OwnerCreateMixin:
    def form_valid(self, form: ModelForm) -> HttpResponse:
        """Автопривязка владельца к текущему пользователю."""
        form.instance.owner = self.request.user
        return super().form_valid(form)
