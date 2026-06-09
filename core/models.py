from django.db import models
from django.contrib.auth.models import User
import uuid


# Helper function to generate unique room code
def generate_room_code():
    return uuid.uuid4().hex[:8].upper()


# 1. User Profile
class UserProfile(models.Model):
    user            = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


# 2. Meeting Room
class MeetingRoom(models.Model):
    room_name  = models.CharField(max_length=100)
    room_code  = models.CharField(max_length=20, unique=True, default=generate_room_code)
    host       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active  = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.room_name} ({self.room_code})"


# 3. Participant
class Participant(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE)
    room      = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE, related_name='participants')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'room')

    def __str__(self):
        return f"{self.user.username} in {self.room.room_name}"


# 4. Chat Message
class ChatMessage(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE)
    room      = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE, related_name='messages')
    message   = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.user.username}: {self.message[:40]}"


# 5. Shared File
class SharedFile(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE)
    room        = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE, related_name='files')
    file        = models.FileField(upload_to='shared_files/')
    file_name   = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file_name} by {self.user.username}"