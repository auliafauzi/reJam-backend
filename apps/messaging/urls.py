from django.urls import path
from . import views

urlpatterns = [
    path("<uuid:conversation_id>/", views.message_list, name="message-list"),
    path("<uuid:conversation_id>/<uuid:message_id>/", views.message_delete, name="message-delete"),
]
