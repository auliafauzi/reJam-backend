from django.urls import path

from .views import TesterSignupCreateView

urlpatterns = [
    path("join/", TesterSignupCreateView.as_view(), name="tester-signup-join"),
]
