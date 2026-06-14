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

    # Only the band admin or the invited user may access this conversation
    if request.user != conv.user and request.user != conv.band.admin:
        return Response({"error": "Forbidden"}, status=403)

    if request.method == "GET":
        messages = conv.messages.select_related("sender").all()
        return Response(MessageSerializer(messages, many=True).data)

    # POST — send a message
    text = request.data.get("text", "").strip()
    if not text:
        return Response({"error": "text is required"}, status=400)

    from_band = request.user == conv.band.admin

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
