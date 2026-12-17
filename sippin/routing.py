"""Root routing configuration for Django Channels."""

from chat.routing import websocket_urlpatterns as chat_websocket_urlpatterns

websocket_urlpatterns = [
    *chat_websocket_urlpatterns,
]
