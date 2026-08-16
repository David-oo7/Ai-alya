import json

from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):
    """Realtime thinking/talking/emotion holatlarini yuborish uchun WebSocket.
    Asosiy AI javobi hali ham /api/chat/ orqali olinadi; bu consumer
    frontendga "AI o'ylayapti" kabi oraliq holatlarni yuborish uchun ishlatiladi.
    """

    async def connect(self):
        self.room_group_name = f"chat_{self.scope['url_route']['kwargs']['telegram_id']}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        event_type = data.get('type')
        if event_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {'type': 'chat_event', 'payload': {'type': 'thinking'}},
            )

    async def chat_event(self, event):
        await self.send(text_data=json.dumps(event['payload']))
