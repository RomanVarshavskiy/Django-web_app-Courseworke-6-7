from django.urls import path

from message.apps import MessageConfig
from message.views import MessageListView, MessageDetailView, MessageUpdateView, \
    MessageDeleteView, MessageCreateView

app_name = MessageConfig.name

urlpatterns = [
    path("messages_list/", MessageListView.as_view(), name="messages_list"),
    path("message_create/", MessageCreateView.as_view(), name="message_create"),
    path("message_detail/<int:pk>/", MessageDetailView.as_view(), name="message_detail"),
    path("message_update/<int:pk>/", MessageUpdateView.as_view(), name="message_update"),
    path("message_delete/<int:pk>/", MessageDeleteView.as_view(), name="message_delete"),
]
