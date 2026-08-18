import uuid
from django.db import models
from django.conf import settings


class Message(models.Model):
    """
    A single message in a 1-on-1 Conversation.
    sender = the user who sent it (either the jam session admin or the invited user).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        "jam_sessions.Conversation", on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_messages",
    )
    # True if sent by jam session admin side, False if sent by the invited user
    from_session_manager = models.BooleanField(default=False)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "messages"
        ordering = ["created_at"]

    def __str__(self):
        side = "Session Manager" if self.from_session_manager else "User"
        return f"[{self.conversation}] {side}: {self.text[:40]}"


class SupportConversation(models.Model):
    TOPIC_CHOICES = [
        ('investor', 'Be our investor'),
        ('donate', 'Donate'),
        ('join_team', 'Join our team'),
        ('add_studio', 'Add studio to our database'),
        ('additional_player', 'Be our additional player'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_conversations'
    )
    topic = models.CharField(max_length=30, choices=TOPIC_CHOICES)
    is_unlocked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'support_conversations'
        unique_together = [('user', 'topic')]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} → {self.topic}"

class SupportMessage(models.Model):
    conversation = models.ForeignKey(
        SupportConversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_messages'
    )
    text = models.TextField()
    from_user = models.BooleanField(default=True)  # True = user, False = superadmin
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'support_messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender} → {self.conversation.topic}: {self.text[:40]}"