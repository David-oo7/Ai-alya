from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import UserProfile
from .models import Memory
from .serializers import MemorySerializer


@api_view(['GET', 'POST', 'DELETE'])
def memory_list(request):
    telegram_id = request.data.get('telegram_id') or request.query_params.get('telegram_id')
    if not telegram_id:
        return Response({'detail': 'telegram_id kerak.'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(telegram_id=telegram_id)

    if request.method == 'GET':
        memories = Memory.objects.filter(user=profile).order_by('-created_at')
        return Response(MemorySerializer(memories, many=True).data)

    if request.method == 'POST':
        content = request.data.get('content', '').strip()
        if not content:
            return Response({'detail': 'content kerak.'}, status=400)
        memory = Memory.objects.create(user=profile, content=content)
        return Response(MemorySerializer(memory).data, status=201)

    if request.method == 'DELETE':
        memory_id = request.data.get('memory_id')
        Memory.objects.filter(user=profile, id=memory_id).delete()
        return Response(status=204)
