from django.urls import path

from . import views

app_name = 'trails'

urlpatterns = [
    path('', views.trail_list, name='list'),
    path('new/', views.trail_create, name='create'),
    path('<int:pk>/', views.trail_detail, name='detail'),
    path('<int:pk>/edit/', views.trail_update, name='update'),
    path('<int:pk>/delete/', views.trail_delete, name='delete'),
]
