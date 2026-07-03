from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path("signup/", views.signup, name="signup"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("me/", views.me, name="me"),
    path('user/delete-account/', views.delete_account, name='delete-account'),

    # Onboarding steps (all require authentication)
    path("onboarding/step2/", views.onboarding_step2, name="onboarding-step2"),
    path("onboarding/step3/", views.onboarding_step3, name="onboarding-step3"),
    path("onboarding/step4/", views.onboarding_step4, name="onboarding-step4"),
    path("onboarding/step5/", views.onboarding_step5, name="onboarding-step5"),
    path("onboarding/step5b/", views.onboarding_step5b, name="onboarding-step5b"),
    path("onboarding/step6/", views.onboarding_step6, name="onboarding-step6"),

]
