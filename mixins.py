from django.http import HttpResponseForbidden
from django.views.generic import ListView


class OwnerRequiredMixin:
    """Позволяет доступ к объекту только его владельцу/суперюзеру (или менеджеру)."""
    def dispatch(self, request, *args, **kwargs):
        # Для списочных представлений объекта нет — пропускаем проверку по объекту
        if isinstance(self, ListView):
            return super().dispatch(request, *args, **kwargs)

        obj = self.get_object()
        user = request.user

        if user.is_superuser or user.groups.filter(name='Manager').exists():
            return super().dispatch(request, *args, **kwargs)

        if getattr(obj, "owner_id", None) != user.id:
            return HttpResponseForbidden("Доступ запрещён.")
        return super().dispatch(request, *args, **kwargs)

    def handle_no_permission(self):
        # Возвращаем 403 вместо редиректа при недостатке прав на объект
        return HttpResponseForbidden("Недостаточно прав")

class OwnerQuerysetMixin:
    """
    Для List/Detail базовый queryset:
    - суперпользователь: все;
    - группа 'Manager': все (только просмотр);
    - иначе: только свои объекты.
    """

    def get_queryset(self):
        """Ограничим базовый queryset владельцем для безопасности (кроме суперпользователя)."""
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.groups.filter(name="Manager").exists():
            return qs
        return qs.filter(owner=user)


class OwnerCreateMixin:
    def form_valid(self, form):
        """Автопривязка владельца к текущему пользователю."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


