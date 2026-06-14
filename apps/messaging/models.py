import uuid
from django.db import models
from django.conf import settings


class Message(models.Model):
    """
    A single message in a 1-on-1 Conversation.
    sender = the user who sent it (either the band admin or the invited user).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        "bands.Conversation", on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_messages",
    )
    # True if sent by band admin side, False if sent by the invited user
    from_band = models.BooleanField(default=False)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "messages"
        ordering = ["created_at"]

    def __str__(self):
        side = "Band" if self.from_band else "User"
        return f"[{self.conversation}] {side}: {self.text[:40]}"
