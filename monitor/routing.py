from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/monitor/', consumers.MonitorConsumer.as_asgi()),
]