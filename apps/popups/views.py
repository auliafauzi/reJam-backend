import logging

from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Popup, PopupImpression
from .rule_engine import evaluate, RuleEvaluationError
from .serializers import (
    PopupSerializer,
    PopupImpressionCreateSerializer,
    PopupImpressionUpdateSerializer,
)

logger = logging.getLogger(__name__)


def _already_satisfied(user, popup):
    """
    Check PopupImpression history against this popup's frequency rule.
    Returns True if the popup should be withheld (already shown per its rule).
    """
    impressions = PopupImpression.objects.filter(user=user, popup=popup)

    if popup.frequency == Popup.Frequency.ONCE_EVER:
        return impressions.exists()

    if popup.frequency == Popup.Frequency.ONCE_PER_DAY:
        today = timezone.now().date()
        return impressions.filter(shown_at__date=today).exists()

    if popup.frequency == Popup.Frequency.UNTIL_DISMISSED:
        return impressions.filter(dismissed_at__isnull=False).exists()

    # EVERY_LOGIN — never withheld based on history
    return False


class ActivePopupsView(generics.ListAPIView):
    """
    GET /api/popups/active/
    Returns popups that qualify for the current user right now: active,
    within their date window, passing their (possibly nested) targeting
    rules, and not already satisfied per their frequency setting.
    Ordered by priority (highest first).
    """
    serializer_class = PopupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        now = timezone.now()

        candidates = Popup.objects.filter(is_active=True).filter(
            active_from__isnull=True
        ) | Popup.objects.filter(is_active=True, active_from__lte=now)
        candidates = candidates.filter(
            active_until__isnull=True
        ) | candidates.filter(active_until__gte=now)
        candidates = candidates.distinct()

        qualifying_ids = []
        for popup in candidates:
            try:
                if not evaluate(popup.condition_rules, user):
                    continue
            except RuleEvaluationError:
                logger.warning(
                    "Skipping popup %s (%s) — malformed condition_rules",
                    popup.id, popup.title, exc_info=True,
                )
                continue

            if _already_satisfied(user, popup):
                continue

            qualifying_ids.append(popup.id)

        return Popup.objects.filter(id__in=qualifying_ids).order_by("-priority", "-created_at")


class PopupImpressionCreateView(generics.CreateAPIView):
    """
    POST /api/popups/<popup_id>/impression/
    Call this when a popup is actually displayed to the user. Returns the
    impression's id, which the client should hold onto to later report
    dismissal or a CTA click via PopupImpressionUpdateView.
    """
    serializer_class = PopupImpressionCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        popup = get_object_or_404(Popup, id=self.kwargs["popup_id"])
        serializer.save(user=self.request.user, popup=popup)


class PopupImpressionUpdateView(generics.UpdateAPIView):
    """
    PATCH /api/popups/impression/<impression_id>/
    Body: {"dismissed_at": "<iso datetime>"} and/or {"clicked_cta": true}
    """
    serializer_class = PopupImpressionUpdateSerializer
    permission_classes = [IsAuthenticated]
    lookup_url_kwarg = "impression_id"

    def get_queryset(self):
        # Scope to the current user so one user can't update another's
        # impression record by guessing an id.
        return PopupImpression.objects.filter(user=self.request.user)
