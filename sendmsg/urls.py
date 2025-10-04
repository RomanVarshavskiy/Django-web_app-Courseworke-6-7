from django.urls import path

from sendmsg.apps import SendmsgConfig
from sendmsg.views import RecipientListView, RecipientDetailView, RecipientUpdateView, \
    RecipientDeleteView, RecipientCreateView

app_name = SendmsgConfig.name

urlpatterns = [
    path("sendmsg/recipients_list/", RecipientListView.as_view(), name="recipients_list"),
    path("sendmsg/recipient_create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("sendmsg/recipient_detail/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"),
    path("sendmsg/recipient_update/<int:pk>/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("sendmsg/recipient_delete/<int:pk>/", RecipientDeleteView.as_view(), name="recipient_delete"),
]
