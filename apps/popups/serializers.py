from rest_framework import serializers

from .models import Popup, PopupImpression


class PopupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Popup
        fields = [
            "id",
            "title",
            "body",
            "image_url",
            "cta_text",
            "cta_action",
            "popup_type",
            "priority",
        ]


class PopupImpressionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PopupImpression
        fields = ["id", "popup", "shown_at"]
        read_only_fields = ["id", "shown_at"]


class PopupImpressionUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PopupImpression
        fields = ["dismissed_at", "clicked_cta"]
