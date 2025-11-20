from django.contrib import admin

from mailing.models import Attempt, Mailing, Recipient  # название модели


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "full_name",
        "email",
        "comment",
    )
    list_filter = (
        "email",
        "full_name",
    )
    search_fields = (
        "email",
        "full_name",
    )


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "message",
        "status",
        "first_send",
    )
    list_filter = (
        "status",
        "message",
    )
    search_fields = ("status",)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "attempted_at",
        "status",
        "server_response",
        "message",
    )
    list_filter = ("status",)
    search_fields = (
        "status",
        "mailing",
        "recipient",
    )
