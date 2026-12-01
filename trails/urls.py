from django.urls import path

from . import views

app_name = 'trails'

urlpatterns = [
    path('', views.trail_list, name='list'),
    path('new/', views.trail_create, name='create'),
    path('<int:pk>/', views.trail_detail, name='detail'),
    path('<int:pk>/edit/', views.trail_update, name='update'),
    path('<int:pk>/delete/', views.trail_delete, name='delete'),
    path('<int:trail_pk>/review/', views.review_create, name='review_create'),
    path('reviews/<int:pk>/edit/', views.review_update, name='review_update'),
    path('reviews/<int:pk>/delete/', views.review_delete, name='review_delete'),
    path('<int:trail_pk>/hazards/new/', views.hazard_create, name='hazard_create'),
    path('hazards/<int:pk>/edit/', views.hazard_update, name='hazard_update'),
    path('hazards/<int:pk>/delete/', views.hazard_delete, name='hazard_delete'),
    path('hazards/<int:pk>/status/', views.hazard_status, name='hazard_status'),
]
