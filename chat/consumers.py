import logging
from typing import Any, Dict, Optional

from asgiref.sync import sync_to_async
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model

from .models import ChatMessage

logger = logging.getLogger(__name__)


class ChatConsumer(AsyncJsonWebsocketConsumer):
    """
    Handles websocket connections for the shared chat room.

    Expects authenticated users. Messages older than six hours are purged as
    part of the lifecycle to keep conversations fresh.
    """

    async def connect(self):
        user = self.scope['user']
        if not user.is_authenticated:
            await self.close(code=4401)  # 4401: custom auth code
            return

        self.room_name = self.scope['url_route']['kwargs'].get('room_name', 'lounge')
        self.group_name = f'chat_{self.room_name}'

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        await self._prune_stale_messages()
        await self._send_recent_history()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content: Dict[str, Any], **kwargs):
        action = content.get('action')
        if action == 'send_message':
            await self._handle_send_message(content)
        else:
            await self._send_error('Unsupported action.')

    async def chat_message(self, event: Dict[str, Any]):
        logger.warning(f"CHAT MESSAGE EVENT: {event}")
        await self.send_json({
            'type': 'chat.message',
            'message': event['message'],
        })

    async def chat_error(self, event: Dict[str, Any]):
        await self.send_json({
            'type': 'chat.error',
            'error': event['error'],
        })

    async def _handle_send_message(self, content: Dict[str, Any]):
        user = self.scope['user']

        text = (content.get('content') or '').strip()
        if not text:
            await self._send_error('Message cannot be empty.')
            return

        parent_id = content.get('parent_id')
        parent = None
        if parent_id:
            parent = await database_sync_to_async(self._get_parent_message)(parent_id)
            if parent is None:
                await self._send_error('Referenced message does not exist anymore.')
                return

        message = await database_sync_to_async(ChatMessage.objects.create_message)(
            user=user,
            content=text,
            room_name=self.room_name,
            parent=parent,
        )

        payload = await database_sync_to_async(message.as_payload)()
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'chat_message',
                'message': payload,
            },
        )
        await self._prune_stale_messages()

    async def _send_recent_history(self):
        messages = await database_sync_to_async(list)(
            ChatMessage.objects.recent_messages(room_name=self.room_name)
        )
        for message in messages:
            payload = await database_sync_to_async(message.as_payload)()
            await self.send_json({
                'type': 'chat.message',
                'message': payload,
            })

    async def _prune_stale_messages(self):
        await database_sync_to_async(ChatMessage.prune_stale_messages)()

    def _get_parent_message(self, message_id: int) -> Optional[ChatMessage]:
        try:
            return ChatMessage.objects.get(id=message_id, room_name=self.room_name)
        except ChatMessage.DoesNotExist:
            return None

    async def _send_error(self, message: str):
        await self.send_json({
            'type': 'chat.error',
            'error': message,
        })
