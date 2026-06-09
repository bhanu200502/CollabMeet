from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LoginForm, CreateRoomForm
from .models import UserProfile, MeetingRoom, Participant, ChatMessage, SharedFile


# Register View
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = RegisterForm()

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            messages.success(request, 'Account created! Please login.')
            return redirect('login')
        else:
            messages.error(request, 'Please fix the errors below.')

    return render(request, 'auth/register.html', {'form': form})


# Login View
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm()

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')

    return render(request, 'auth/login.html', {'form': form})


# Logout View
def logout_view(request):
    logout(request)
    return redirect('login')


# Dashboard View
@login_required(login_url='login')
def dashboard_view(request):
    my_rooms    = MeetingRoom.objects.filter(host=request.user, is_active=True)
    joined_rooms = Participant.objects.filter(user=request.user).select_related('room')
    recent_files = SharedFile.objects.filter(user=request.user).order_by('-uploaded_at')[:5]

    context = {
        'my_rooms':     my_rooms,
        'joined_rooms': joined_rooms,
        'recent_files': recent_files,
    }
    return render(request, 'dashboard.html', context)


# Create Room View
@login_required(login_url='login')
def create_room_view(request):
    form = CreateRoomForm()

    if request.method == 'POST':
        form = CreateRoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False)
            room.host = request.user
            room.save()
            # Host automatically joins as participant
            Participant.objects.create(user=request.user, room=room)
            messages.success(request, f'Room "{room.room_name}" created!')
            return redirect('room', room_code=room.room_code)

    return render(request, 'create_room.html', {'form': form})


# Join Room View
@login_required(login_url='login')
def join_room_view(request):
    if request.method == 'POST':
        room_code = request.POST.get('room_code', '').strip().upper()
        try:
            room = MeetingRoom.objects.get(room_code=room_code, is_active=True)
            # Add user as participant if not already
            Participant.objects.get_or_create(user=request.user, room=room)
            return redirect('room', room_code=room.room_code)
        except MeetingRoom.DoesNotExist:
            messages.error(request, 'Room not found. Check the room code.')

    return render(request, 'join_room.html')


# Meeting Room View
@login_required(login_url='login')
def room_view(request, room_code):
    room = get_object_or_404(MeetingRoom, room_code=room_code, is_active=True)

    # Check if user is a participant
    is_participant = Participant.objects.filter(user=request.user, room=room).exists()
    if not is_participant:
        messages.error(request, 'You are not a participant of this room.')
        return redirect('dashboard')

    participants = Participant.objects.filter(room=room).select_related('user')
    chat_messages = ChatMessage.objects.filter(room=room).order_by('timestamp')
    shared_files  = SharedFile.objects.filter(room=room).order_by('-uploaded_at')

    context = {
        'room':          room,
        'participants':  participants,
        'chat_messages': chat_messages,
        'shared_files':  shared_files,
        'is_host':       room.host == request.user,
    }
    return render(request, 'room.html', context)


# Leave Room View
@login_required(login_url='login')
def leave_room_view(request, room_code):
    room = get_object_or_404(MeetingRoom, room_code=room_code)
    Participant.objects.filter(user=request.user, room=room).delete()

    # If host leaves, deactivate the room
    if room.host == request.user:
        room.is_active = False
        room.save()
        messages.success(request, 'You ended the meeting.')
    else:
        messages.success(request, 'You left the meeting.')

    return redirect('dashboard')


# Upload File View
@login_required(login_url='login')
def upload_file_view(request, room_code):
    room = get_object_or_404(MeetingRoom, room_code=room_code)

    if request.method == 'POST' and request.FILES.get('file'):
        uploaded = request.FILES['file']
        SharedFile.objects.create(
            user=request.user,
            room=room,
            file=uploaded,
            file_name=uploaded.name
        )
        messages.success(request, 'File uploaded successfully.')

    return redirect('room', room_code=room_code)