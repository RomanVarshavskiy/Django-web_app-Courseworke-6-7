from django.contrib import admin

from mailing.models import Recipient, Mailing, Attempt, OnDemandSend  # название модели


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "email",
        "full_name",
        "comment",
    )
    list_filter = (
        "email",
        "full_name",
        "comment",
    )
    search_fields = (
        "email",
        "full_name",
    )


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "status",
        "first_send",
        "end_send",
        "message",
    )
    list_filter = ("status", "first_send", "message",)
    search_fields = ("status", "first_send",)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "attempted_at",
        "status",
        "server_response",
        "mailing",
        "recipient",
        "message",
    )
    list_filter = ("status", "server_response",)
    search_fields = ("status", "mailing", "recipient",)


