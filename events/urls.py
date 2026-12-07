from django.urls import path

from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list, name='list'),
    path('new/', views.event_create, name='create'),
    path('<int:pk>/', views.event_detail, name='detail'),
    path('<int:pk>/edit/', views.event_update, name='update'),
    path('<int:pk>/delete/', views.event_delete, name='delete'),
    path('<int:pk>/rsvp/', views.event_rsvp, name='rsvp'),
    path('<int:pk>/chat/', views.event_chat_post, name='chat_post'),
    path('<int:pk>/chat/messages/', views.event_chat_messages, name='chat_messages'),
]
