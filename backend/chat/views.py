from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import UserProfile
from memory.services import get_relevant_memories, maybe_store_memory
from assistant.ai_service import AIService
from .models import Conversation, Message
from .serializers import ConversationSerializer


@api_view(['POST'])
def send_message(request):
    telegram_id = request.data.get('telegram_id')
    text = request.data.get('message', '').strip()
    conversation_id = request.data.get('conversation_id')

    if not telegram_id or not text:
        return Response({'detail': 'telegram_id va message majburiy.'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(telegram_id=telegram_id)

    if conversation_id:
        conversation, _ = Conversation.objects.get_or_create(id=conversation_id, user=profile)
    else:
        conversation = Conversation.objects.create(user=profile, title=text[:40])

    Message.objects.create(conversation=conversation, role='user', content=text)

    history = [
        {'role': m.role, 'content': m.content}
        for m in conversation.messages.order_by('created_at')[:20]
    ]

    memories = get_relevant_memories(profile, text)
    if memories:
        memory_context = "Foydalanuvchi haqida ma'lum faktlar: " + "; ".join(memories)
        history.insert(0, {'role': 'user', 'content': memory_context})

    ai_service = AIService()
    result = ai_service.get_response(text, history)

    ai_message = Message.objects.create(
        conversation=conversation,
        role='assistant',
        content=result['text'],
        emotion=result['emotion'],
        animation=result['animation'],
    )

    maybe_store_memory(profile, text)

    return Response({
        'conversation_id': conversation.id,
        'message_id': ai_message.id,
        'text': result['text'],
        'emotion': result['emotion'],
        'animation': result['animation'],
        'voice': result['voice'],
    })


@api_view(['GET'])
def conversation_history(request, conversation_id):
    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        return Response({'detail': 'Topilmadi.'}, status=404)
    return Response(ConversationSerializer(conversation).data)
