from django.urls import path

from mailing.apps import MailingConfig
from mailing.views import RecipientListView, RecipientDetailView, RecipientUpdateView, \
    RecipientDeleteView, RecipientCreateView, MailingListView, MailingDetailView, MailingUpdateView, \
    MailingDeleteView, MailingCreateView

app_name = MailingConfig.name

urlpatterns = [
    path("mailing/recipients_list/", RecipientListView.as_view(), name="recipients_list"),
    path("mailing/recipient_create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("mailing/recipient_detail/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"),
    path("mailing/recipient_update/<int:pk>/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("mailing/recipient_delete/<int:pk>/", RecipientDeleteView.as_view(), name="recipient_delete"),
    path("mailing/mailings_list/", MailingListView.as_view(), name="mailings_list"),
    path("mailing/mailing_create/", MailingCreateView.as_view(), name="mailing_create"),
    path("mailing/mailing_detail/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("mailing/mailing_update/<int:pk>/", MailingUpdateView.as_view(), name="mailing_update"),
    path("mailing/mailing_delete/<int:pk>/", MailingDeleteView.as_view(), name="mailing_delete"),
]
