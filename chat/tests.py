from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import ChatMessage, RETENTION_DELTA

User = get_user_model()


class ChatMessageModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='tester',
            password='pass1234',
        )

    def test_recent_messages_filters_by_retention_window(self):
        old_message = ChatMessage.objects.create(
            user=self.user,
            content='Old news',
            created_at=timezone.now() - RETENTION_DELTA - timedelta(minutes=1),
        )
        old_message.save(update_fields=['created_at'])

        recent_message = ChatMessage.objects.create(
            user=self.user,
            content='Fresh updates',
        )

        results = list(ChatMessage.objects.recent_messages())

        self.assertIn(recent_message, results)
        self.assertNotIn(old_message, results)

    def test_prune_stale_messages_deletes_records(self):
        stale = ChatMessage.objects.create(
            user=self.user,
            content='Goodbye',
            created_at=timezone.now() - RETENTION_DELTA - timedelta(minutes=5),
        )
        stale.save(update_fields=['created_at'])

        ChatMessage.prune_stale_messages()

        self.assertFalse(ChatMessage.objects.filter(id=stale.id).exists())


class ChatRoomViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='viewer@example.com',
            username='viewer',
            password='pass1234',
        )

    def test_requires_authentication(self):
        response = self.client.get(reverse('chat:room_default'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('account_login'), response.url)

    def test_recent_messages_in_context(self):
        self.client.force_login(self.user)
        ChatMessage.objects.create(user=self.user, content='Hello lounge!')

        response = self.client.get(reverse('chat:room_default'))

        self.assertEqual(response.status_code, 200)
        recent_messages = response.context['recent_messages']
        self.assertTrue(any(msg['content'] == 'Hello lounge!' for msg in recent_messages))
