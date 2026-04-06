from django.urls import path
from django.views.decorators.cache import cache_page

from mailing.apps import MailingConfig
from mailing.views import (AttemptDetailView, AttemptListView, MailingCreateView, MailingDeleteView, MailingDetailView,
                           MailingDisableView, MailingEnableView, MailingListView, MailingSendView, MailingUpdateView,
                           RecipientCreateView, RecipientDeleteView, RecipientDetailView, RecipientListView,
                           RecipientUpdateView, home)

app_name = MailingConfig.name

urlpatterns = [
    path("home/", home, name="home"),
    path("recipients_list/", RecipientListView.as_view(), name="recipients_list"),
    path("recipient_create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("recipient_detail/<int:pk>/", cache_page(60)(RecipientDetailView.as_view()), name="recipient_detail"),
    path("recipient_update/<int:pk>/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("recipient_delete/<int:pk>/", RecipientDeleteView.as_view(), name="recipient_delete"),
    path("mailings_list/", MailingListView.as_view(), name="mailings_list"),
    path("mailing_create/", MailingCreateView.as_view(), name="mailing_create"),
    path("mailing_detail/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("mailing_update/<int:pk>/", MailingUpdateView.as_view(), name="mailing_update"),
    path("mailing_delete/<int:pk>/", MailingDeleteView.as_view(), name="mailing_delete"),
    path("mailing_send/<int:pk>/", MailingSendView.as_view(), name="mailing_send"),
    path("mailing_disable/<int:pk>/", MailingDisableView.as_view(), name="mailing_disable"),
    path("mailing_enable/<int:pk>/", MailingEnableView.as_view(), name="mailing_enable"),
    path("attempts_list/", AttemptListView.as_view(), name="attempts_list"),
    path("attempt_detail/<int:pk>/", AttemptDetailView.as_view(), name="attempt_detail"),
]
