import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import MeetingRoom, ChatMessage


class RoomConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_code  = self.scope['url_route']['kwargs']['room_code']
        self.room_group  = f'room_{self.room_code}'
        self.user        = self.scope['user']

        # Join room group
        await self.channel_layer.group_add(
            self.room_group,
            self.channel_name
        )
        await self.accept()

        # Notify others that user joined
        await self.channel_layer.group_send(
            self.room_group,
            {
                'type':     'user_join',
                'username': self.user.username,
                'user_id':  self.user.id,
            }
        )

    async def disconnect(self, close_code):
        # Notify others that user left
        await self.channel_layer.group_send(
            self.room_group,
            {
                'type':     'user_leave',
                'username': self.user.username,
                'user_id':  self.user.id,
            }
        )

        await self.channel_layer.group_discard(
            self.room_group,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type')

        # Chat message
        if msg_type == 'chat_message':
            await self.save_message(data['message'])
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':     'chat_message',
                    'message':  data['message'],
                    'username': self.user.username,
                }
            )

        # WebRTC signaling
        elif msg_type == 'offer':
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':    'webrtc_offer',
                    'offer':   data['offer'],
                    'sender':  self.user.username,
                    'sender_id': self.user.id,
                }
            )

        elif msg_type == 'answer':
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':    'webrtc_answer',
                    'answer':  data['answer'],
                    'sender':  self.user.username,
                    'sender_id': self.user.id,
                }
            )

        elif msg_type == 'ice_candidate':
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':      'webrtc_ice',
                    'candidate': data['candidate'],
                    'sender':    self.user.username,
                    'sender_id': self.user.id,
                }
            )

        # Whiteboard
        elif msg_type == 'draw':
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':   'whiteboard_draw',
                    'x0':     data['x0'],
                    'y0':     data['y0'],
                    'x1':     data['x1'],
                    'y1':     data['y1'],
                    'color':  data['color'],
                    'size':   data['size'],
                    'sender': self.user.username,
                }
            )

        elif msg_type == 'clear_board':
            await self.channel_layer.group_send(
                self.room_group,
                {
                    'type':   'whiteboard_clear',
                    'sender': self.user.username,
                }
            )

    # ── Event Handlers ─────────────────────────────────────

    async def user_join(self, event):
        await self.send(text_data=json.dumps({
            'type':     'user_join',
            'username': event['username'],
            'user_id':  event['user_id'],
        }))

    async def user_leave(self, event):
        await self.send(text_data=json.dumps({
            'type':     'user_leave',
            'username': event['username'],
            'user_id':  event['user_id'],
        }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type':     'chat_message',
            'message':  event['message'],
            'username': event['username'],
        }))

    async def webrtc_offer(self, event):
        await self.send(text_data=json.dumps({
            'type':      'offer',
            'offer':     event['offer'],
            'sender':    event['sender'],
            'sender_id': event['sender_id'],
        }))

    async def webrtc_answer(self, event):
        await self.send(text_data=json.dumps({
            'type':      'answer',
            'answer':    event['answer'],
            'sender':    event['sender'],
            'sender_id': event['sender_id'],
        }))

    async def webrtc_ice(self, event):
        await self.send(text_data=json.dumps({
            'type':      'ice_candidate',
            'candidate': event['candidate'],
            'sender':    event['sender'],
            'sender_id': event['sender_id'],
        }))

    async def whiteboard_draw(self, event):
        await self.send(text_data=json.dumps({
            'type':   'draw',
            'x0':     event['x0'],
            'y0':     event['y0'],
            'x1':     event['x1'],
            'y1':     event['y1'],
            'color':  event['color'],
            'size':   event['size'],
            'sender': event['sender'],
        }))

    async def whiteboard_clear(self, event):
        await self.send(text_data=json.dumps({
            'type':   'clear_board',
            'sender': event['sender'],
        }))

    # ── Database Helper ─────────────────────────────────────

    @database_sync_to_async
    def save_message(self, message):
        room = MeetingRoom.objects.get(room_code=self.room_code)
        ChatMessage.objects.create(
            user=self.user,
            room=room,
            message=message
        )