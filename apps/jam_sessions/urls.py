from django.urls import path
from . import views

urlpatterns = [
    path("", views.jam_session_list, name="jam-session-list"),
    path("<uuid:jam_session_id>/", views.jam_session_detail, name="jam-session-detail"),
    path("<uuid:jam_session_id>/invite/", views.invite_user, name="jam-session-invite"),
    path("<uuid:jam_session_id>/conversation/", views.get_conversation, name="jam-session-conversation"),
    path("genres/", views.genre_list, name="genre-list"),
    path("instruments/", views.instrument_list, name="instrument-list"),
    path("<uuid:jam_session_id>/request-delete/", views.request_jam_session_delete, name="request-delete"),
    path("<uuid:jam_session_id>/force-match/", views.force_match, name="force-match"),
]