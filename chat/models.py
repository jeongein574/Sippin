from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


RETENTION_DELTA = timedelta(hours=6)


class ChatMessageQuerySet(models.QuerySet):
    """Custom queryset with helpers around retention windows."""

    def recent(self):
        cutoff = timezone.now() - RETENTION_DELTA
        return self.filter(created_at__gte=cutoff)

    def for_room(self, room_name: str):
        return self.filter(room_name=room_name)

    def prune_expired(self):
        cutoff = timezone.now() - RETENTION_DELTA
        return self.filter(created_at__lt=cutoff).delete()


class ChatMessageManager(models.Manager.from_queryset(ChatMessageQuerySet)):  # type: ignore[misc]
    """Custom manager exposing retention utilities."""

    def create_message(self, *, user, content: str, room_name: str = 'lounge', parent=None):
        message = self.model(
            user=user,
            content=content,
            room_name=room_name,
            parent=parent,
        )
        message.full_clean()
        message.save()
        return message

    def recent_messages(self, room_name: str = 'lounge'):
        return self.for_room(room_name).recent().select_related('user', 'parent', 'parent__user')


class ChatMessage(models.Model):
    """A message in the shared chat room."""

    room_name = models.CharField(max_length=50, default='lounge', db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    content = models.TextField(max_length=1000)
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='replies',
        help_text='Optional parent message if this is a reply.',
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ChatMessageManager()

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user} @ {self.created_at:%Y-%m-%d %H:%M:%S}: {self.content[:30]}"

    def as_payload(self):
        """Serializable representation for websocket broadcasts."""
        return {
            'id': self.id,
            'room': self.room_name,
            'content': self.content,
            'sender': self.user.username or self.user.email,
            'timestamp': self.created_at.isoformat(),
            'parent_id': self.parent_id,
            'parent_sender': self.parent.user.username if self.parent and self.parent.user else None,
            'parent_content': self.parent.content if self.parent else None,
        }

    @classmethod
    def prune_stale_messages(cls):
        """Delete messages that fall outside the six-hour retention window."""
        cls.objects.prune_expired()
