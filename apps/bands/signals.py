from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Band
from apps.users.models import User


@receiver(post_save, sender=Band)
def on_band_saved(sender, instance, created, **kwargs):
    """Trigger matchmaking when a new band is created."""
    if created:
        from .matchmaking import run_matchmaking_for_band
        run_matchmaking_for_band(instance)


@receiver(post_save, sender=User)
def on_user_saved(sender, instance, created, **kwargs):
    """Trigger matchmaking when a user completes onboarding."""
    if instance.onboarding_complete and not created:
        # Only fire when onboarding_complete flips to True
        from .matchmaking import run_matchmaking_for_user
        run_matchmaking_for_user(instance)