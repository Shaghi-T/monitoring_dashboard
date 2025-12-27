import json
from channels.generic.websocket import AsyncWebsocketConsumer


class MonitorConsumer(AsyncWebsocketConsumer):
    # لیست همه کانکشن‌های فعال
    connections = []
    
    async def connect(self):
        await self.accept()
        MonitorConsumer.connections.append(self)
        print(f">>> Client connected! Total: {len(MonitorConsumer.connections)}")
    
    async def disconnect(self, close_code):
        MonitorConsumer.connections.remove(self)
        print(f">>> Client disconnected! Total: {len(MonitorConsumer.connections)}")
    
    @classmethod
    async def send_to_all(cls, data):
        """ارسال به همه کاربران متصل"""
        for connection in cls.connections:
            await connection.send(text_data=json.dumps(data))
    
    @classmethod
    def broadcast(cls, data):
        """ارسال sync به همه"""
        import asyncio
        for connection in cls.connections:
            asyncio.create_task(connection.send(text_data=json.dumps(data)))