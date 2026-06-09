from django.contrib import admin
from django.contrib.auth.models import User
from .models import UserProfile, MeetingRoom, Participant, ChatMessage, SharedFile


# User Profile Admin
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'created_at']
    search_fields = ['user__username', 'user__email']
    ordering      = ['-created_at']


# Meeting Room Admin
@admin.register(MeetingRoom)
class MeetingRoomAdmin(admin.ModelAdmin):
    list_display  = ['room_name', 'room_code', 'host', 'is_active', 'created_at']
    search_fields = ['room_name', 'room_code', 'host__username']
    list_filter   = ['is_active', 'created_at']
    ordering      = ['-created_at']
    readonly_fields = ['room_code', 'created_at']


# Participant Admin
@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display  = ['user', 'room', 'joined_at']
    search_fields = ['user__username', 'room__room_name']
    ordering      = ['-joined_at']


# Chat Message Admin
@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display  = ['user', 'room', 'message', 'timestamp']
    search_fields = ['user__username', 'room__room_name', 'message']
    list_filter   = ['timestamp']
    ordering      = ['-timestamp']
    readonly_fields = ['timestamp']


# Shared File Admin
@admin.register(SharedFile)
class SharedFileAdmin(admin.ModelAdmin):
    list_display  = ['file_name', 'user', 'room', 'uploaded_at']
    search_fields = ['file_name', 'user__username', 'room__room_name']
    ordering      = ['-uploaded_at']
    readonly_fields = ['uploaded_at']