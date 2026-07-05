from django.urls import path

from .views import ActivePopupsView, PopupImpressionCreateView, PopupImpressionUpdateView

urlpatterns = [
    path("active/", ActivePopupsView.as_view(), name="popups-active"),
    path("<int:popup_id>/impression/", PopupImpressionCreateView.as_view(), name="popup-impression-create"),
    path("impression/<int:impression_id>/", PopupImpressionUpdateView.as_view(), name="popup-impression-update"),
]
