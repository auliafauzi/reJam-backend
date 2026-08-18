from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.jam_sessions.models import Conversation
from .models import Message, SupportConversation, SupportMessage
from .serializers import MessageSerializer, SupportConversationSerializer


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def message_list(request, conversation_id):
    try:
        conv = Conversation.objects.get(pk=conversation_id)
    except Conversation.DoesNotExist:
        return Response({"error": "Conversation not found"}, status=404)

    # Only the jam session admin, superuser, and the invited user may access this conversation
    if request.user != conv.user and request.user != conv.jam_session.admin and not request.user.is_superuser:
        return Response({"error": "Forbidden"}, status=403)

    if request.method == "GET":
        messages = conv.messages.select_related("sender").all()
        return Response(MessageSerializer(messages, many=True).data)

    # POST — send a message
    text = request.data.get("text", "").strip()
    if not text:
        return Response({"error": "text is required"}, status=400)

    from_session_manager = request.user == conv.jam_session.admin or request.user.is_superuser

    # Mark replied if it's the invited user's first message
    if not from_session_manager and not conv.has_replied:
        conv.has_replied = True
        conv.save(update_fields=["has_replied"])

    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        from_session_manager=from_session_manager,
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

    from apps.jam_sessions.serializers import ConversationSerializer
    return Response(ConversationSerializer(conv).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def support_start(request):
    """Create or get a support conversation for the current user + topic."""
    topic = request.data.get('topic')
    valid_topics = [t[0] for t in SupportConversation.TOPIC_CHOICES]
    if topic not in valid_topics:
        return Response({'error': 'Invalid topic.'}, status=400)

    conv, created = SupportConversation.objects.get_or_create(
        user=request.user,
        topic=topic,
    )
    return Response(SupportConversationSerializer(conv).data)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def support_detail(request, conv_id):
    """Get messages or send a message in a support conversation."""
    try:
        if request.user.is_superuser:
            conv = SupportConversation.objects.get(pk=conv_id)
        else:
            conv = SupportConversation.objects.get(pk=conv_id, user=request.user)
    except SupportConversation.DoesNotExist:
        return Response({'error': 'Not found.'}, status=404)

    if request.method == 'GET':
        return Response(SupportConversationSerializer(conv).data)

    # POST — send a message
    text = request.data.get('text', '').strip()
    if not text:
        return Response({'error': 'Text is required.'}, status=400)

    from_user = not request.user.is_superuser
    msg = SupportMessage.objects.create(
        conversation=conv,
        sender=request.user,
        text=text,
        from_user=from_user,
    )

    # Unlock the conversation on first user message
    if from_user and not conv.is_unlocked:
        conv.is_unlocked = True
        conv.save(update_fields=['is_unlocked'])

    return Response(SupportConversationSerializer(conv).data, status=201)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def support_list(request):
    """Superadmin only — list all support conversations."""
    if not request.user.is_superuser:
        return Response({'error': 'Forbidden.'}, status=403)
    convs = SupportConversation.objects.all().prefetch_related('messages')
    return Response(SupportConversationSerializer(convs, many=True).data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def support_list_user(request):
    """Regular user — list their own support conversations."""
    convs = SupportConversation.objects.filter(user=request.user).prefetch_related('messages')
    return Response(SupportConversationSerializer(convs, many=True).data)