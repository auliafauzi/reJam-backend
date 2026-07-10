from django.urls import path
from . import views

urlpatterns = [
    path("", views.band_list, name="band-list"),
    path("<uuid:band_id>/", views.band_detail, name="band-detail"),
    path("<uuid:band_id>/invite/", views.invite_user, name="band-invite"),
    path("<uuid:band_id>/conversation/", views.get_conversation, name="band-conversation"),
    path("genres/", views.genre_list, name="genre-list"),
    path("instruments/", views.instrument_list, name="instrument-list"),
    path("<uuid:band_id>/request-delete/", views.request_band_delete, name="request-delete"),
    path("<uuid:band_id>/force-match/", views.force_match, name="force-match"),
]
