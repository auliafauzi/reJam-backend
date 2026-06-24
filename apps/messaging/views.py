from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.bands.models import Conversation
from .models import Message
from .serializers import MessageSerializer


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def message_list(request, conversation_id):
    try:
        conv = Conversation.objects.get(pk=conversation_id)
    except Conversation.DoesNotExist:
        return Response({"error": "Conversation not found"}, status=404)

    # Only the band admin, superuser, and the invited user may access this conversation
    if request.user != conv.user and request.user != conv.band.admin and not request.user.is_superuser:
        return Response({"error": "Forbidden"}, status=403)

    if request.method == "GET":
        messages = conv.messages.select_related("sender").all()
        return Response(MessageSerializer(messages, many=True).data)

    # POST — send a message
    text = request.data.get("text", "").strip()
    if not text:
        return Response({"error": "text is required"}, status=400)

    from_band = request.user == conv.band.admin or request.user.is_superuser

    # Mark replied if it's the invited user's first message
    if not from_band and not conv.has_replied:
        conv.has_replied = True
        conv.save(update_fields=["has_replied"])

    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        from_band=from_band,
        text=text,
    )
    return Response(MessageSerializer(msg).data, status=status.HTTP_201_CREATED)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def message_delete(request, conversation_id, message_id):
    try:
        msg = Message.objects.get(pk=message_id, conversation_id=conversation_id)
    except Message.DoesNotExist:
        return Response({"error": "Message not found"}, status=404)

    if request.user != msg.sender:
        return Response({"error": "Cannot delete someone else's message"}, status=403)

    msg.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_conversation_status(request, conversation_id):
    try:
        conv = Conversation.objects.get(pk=conversation_id)
    except Conversation.DoesNotExist:
        return Response({"error": "Conversation not found"}, status=404)

    # Only the invited user can update the status
    if request.user != conv.user:
        return Response({"error": "Forbidden"}, status=403)

    status_value = request.data.get("status")
    valid_statuses = ["accepted", "declined", "negotiating"]
    if status_value not in valid_statuses:
        return Response({"error": f"Invalid status. Choose from: {valid_statuses}"}, status=400)

    conv.status = status_value
    conv.save(update_fields=["status"])

    from apps.bands.serializers import ConversationSerializer
    return Response(ConversationSerializer(conv).data)