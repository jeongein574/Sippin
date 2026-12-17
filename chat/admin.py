from django.contrib import admin

from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('room_name', 'user', 'content_preview', 'created_at', 'parent')
    list_filter = ('room_name', 'created_at')
    search_fields = ('content', 'user__email', 'user__username')
    autocomplete_fields = ('user', 'parent')
    ordering = ('-created_at',)

    @admin.display(description='Content')
    def content_preview(self, obj: ChatMessage):
        return obj.content[:50]
