from django.urls import path

from .views import ChatRoomView

app_name = 'chat'

urlpatterns = [
    path('', ChatRoomView.as_view(), name='room_default'),
    path('<str:room_name>/', ChatRoomView.as_view(), name='room'),
]
