from django.urls import path
from . import views

urlpatterns = [
    path('',                              views.login_view,      name='login'),
    path('register/',                     views.register_view,   name='register'),
    path('logout/',                       views.logout_view,     name='logout'),
    path('dashboard/',                    views.dashboard_view,  name='dashboard'),
    path('create-room/',                  views.create_room_view, name='create_room'),
    path('join-room/',                    views.join_room_view,  name='join_room'),
    path('room/<str:room_code>/',         views.room_view,       name='room'),
    path('room/<str:room_code>/leave/',   views.leave_room_view, name='leave_room'),
    path('room/<str:room_code>/upload/',  views.upload_file_view, name='upload_file'),
]