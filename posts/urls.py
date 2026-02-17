from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed, name='feed'),
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:pk>/', views.post_detail, name='post_detail'),
    path('posts/<int:pk>/delete/', views.delete_post, name='delete_post'),
    path('posts/<int:pk>/like/', views.like_toggle, name='like_toggle'),
    path('explore/', views.explore, name='explore'),
]
