from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.views.generic import TemplateView

from .models import ChatMessage, RETENTION_DELTA


class ChatRoomView(LoginRequiredMixin, TemplateView):
    """Renders the chat room page."""

    template_name = 'chat/room.html'
    room_default = 'lounge'

    def get_room_name(self) -> str:
        return self.kwargs.get('room_name', self.room_default)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        room_name = self.get_room_name()
        context.update({
            'room_name': room_name,
            'retention_hours': int(RETENTION_DELTA.total_seconds() // 3600),
        })
        # Provide a snapshot of the most recent messages for progressive enhancement.
        recent_messages = ChatMessage.objects.recent_messages(room_name=room_name)
        context['recent_messages'] = [message.as_payload() for message in recent_messages]
        context['retention_cutoff'] = timezone.now() - RETENTION_DELTA
        return context
