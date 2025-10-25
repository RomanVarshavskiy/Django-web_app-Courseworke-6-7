from django.urls import path

from message.apps import SendmsgConfig
from message.views import RecipientListView, RecipientDetailView, RecipientUpdateView, \
    RecipientDeleteView, RecipientCreateView, MessageListView, MessageDetailView, MessageUpdateView, \
    MessageDeleteView, MessageCreateView, MailingListView, MailingDetailView, MailingUpdateView, \
    MailingDeleteView, MailingCreateView

app_name = SendmsgConfig.name

urlpatterns = [
    path("message/recipients_list/", RecipientListView.as_view(), name="recipients_list"),
    path("message/recipient_create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("message/recipient_detail/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"),
    path("message/recipient_update/<int:pk>/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("message/recipient_delete/<int:pk>/", RecipientDeleteView.as_view(), name="recipient_delete"),
    path("message/messages_list/", MessageListView.as_view(), name="messages_list"),
    path("message/message_create/", MessageCreateView.as_view(), name="message_create"),
    path("message/message_detail/<int:pk>/", MessageDetailView.as_view(), name="message_detail"),
    path("message/message_update/<int:pk>/", MessageUpdateView.as_view(), name="message_update"),
    path("message/message_delete/<int:pk>/", MessageDeleteView.as_view(), name="message_delete"),
    path("message/mailings_list/", MailingListView.as_view(), name="mailings_list"),
    path("message/mailing_create/", MailingCreateView.as_view(), name="mailing_create"),
    path("message/mailing_detail/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("message/mailing_update/<int:pk>/", MailingUpdateView.as_view(), name="mailing_update"),
    path("message/mailing_delete/<int:pk>/", MailingDeleteView.as_view(), name="mailing_delete"),
]
