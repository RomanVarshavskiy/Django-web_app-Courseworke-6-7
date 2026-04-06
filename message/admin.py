from django.contrib import admin

from message.models import Message  # название модели


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "theme",
        "body",
    )
    list_filter = ("theme",)
    search_fields = ("theme",)
