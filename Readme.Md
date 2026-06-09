# CollabMeet - Real-Time Communication & Collaboration Platform

## Project Overview
CollabMeet is a full-stack real-time communication platform built using
Django and WebRTC. It allows multiple users to join video meetings,
chat in real time, share screens, share files, and collaborate
on a live whiteboard.

## Features
- User Registration and Login
- Create and Join Meeting Rooms
- Multi-user Video Calling (WebRTC)
- Real-time Chat (WebSockets)
- Screen Sharing
- File Sharing (PDF, Images, Documents)
- Live Whiteboard (Canvas API + WebSockets)
- Participant Management
- Django Admin Panel

## Technologies Used
- **Frontend**: HTML5, CSS3, JavaScript, Canvas API
- **Backend**: Django 4.2 (Python)
- **Database**: SQLite
- **Real-Time**: WebRTC, Django Channels, WebSockets
- **Server**: Daphne (ASGI)
- **Authentication**: Django Auth System

## Installation Steps

### 1. Clone or download the project
cd CollabMeet

### 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

### 3. Install dependencies
pip install django==4.2 channels==4.0.0 daphne Pillow

### 4. Run migrations
python manage.py makemigrations
python manage.py migrate

### 5. Create superuser
python manage.py createsuperuser

### 6. Start the server
daphne -p 8000 collabmeet.asgi:application

### 7. Open browser
http://127.0.0.1:8000

## Folder Structure
CollabMeet/
├── collabmeet/          # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
├── core/                # Main application
│   ├── models.py        # Database models
│   ├── views.py         # View functions
│   ├── consumers.py     # WebSocket consumers
│   ├── routing.py       # WebSocket URL routing
│   ├── forms.py         # Django forms
│   ├── admin.py         # Admin configuration
│   └── urls.py          # URL patterns
├── templates/           # HTML templates
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── dashboard.html
│   ├── create_room.html
│   ├── join_room.html
│   └── room.html
├── media/               # Uploaded files
├── manage.py
└── README.md

## Architecture
- Browser connects to Daphne ASGI server
- HTTP requests handled by Django views
- WebSocket connections handled by Django Channels consumers
- WebRTC peer connections established between browsers
- SQLite stores users, rooms, messages and files

## Future Enhancements
- Recording meetings
- Background blur
- Breakout rooms
- Mobile app
- Cloud deployment (AWS/Heroku)
- Redis channel layer for production