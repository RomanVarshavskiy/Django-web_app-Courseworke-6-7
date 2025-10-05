from django.urls import path

from sendmsg.apps import SendmsgConfig
from sendmsg.views import RecipientListView, RecipientDetailView, RecipientUpdateView, \
    RecipientDeleteView, RecipientCreateView, MessageListView, MessageDetailView, MessageUpdateView, \
    MessageDeleteView, MessageCreateView, MailingListView, MailingDetailView, MailingUpdateView, \
    MailingDeleteView, MailingCreateView

app_name = SendmsgConfig.name

urlpatterns = [
    path("sendmsg/recipients_list/", RecipientListView.as_view(), name="recipients_list"),
    path("sendmsg/recipient_create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("sendmsg/recipient_detail/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"),
    path("sendmsg/recipient_update/<int:pk>/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("sendmsg/recipient_delete/<int:pk>/", RecipientDeleteView.as_view(), name="recipient_delete"),
    path("sendmsg/messages_list/", MessageListView.as_view(), name="messages_list"),
    path("sendmsg/message_create/", MessageCreateView.as_view(), name="message_create"),
    path("sendmsg/message_detail/<int:pk>/", MessageDetailView.as_view(), name="message_detail"),
    path("sendmsg/message_update/<int:pk>/", MessageUpdateView.as_view(), name="message_update"),
    path("sendmsg/message_delete/<int:pk>/", MessageDeleteView.as_view(), name="message_delete"),
    path("sendmsg/mailings_list/", MailingListView.as_view(), name="mailings_list"),
    path("sendmsg/mailing_create/", MailingCreateView.as_view(), name="mailing_create"),
    path("sendmsg/mailing_detail/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("sendmsg/mailing_update/<int:pk>/", MailingUpdateView.as_view(), name="mailing_update"),
    path("sendmsg/mailing_delete/<int:pk>/", MailingDeleteView.as_view(), name="mailing_delete"),
]
