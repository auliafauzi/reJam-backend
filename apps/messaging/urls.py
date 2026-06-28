from django.urls import path
from . import views

urlpatterns = [
    path("<uuid:conversation_id>/", views.message_list, name="message-list"),
    path("<uuid:conversation_id>/<uuid:message_id>/", views.message_delete, name="message-delete"),
    path("<uuid:conversation_id>/status/", views.update_conversation_status, name="conversation-status"),
    # Support conversations
    path("support/", views.support_list, name="support-list"),
    path("support/start/", views.support_start, name="support-start"),
    path("support/mine/", views.support_list_user, name="support-list-user"),
    path("support/<int:conv_id>/", views.support_detail, name="support-detail"),
]