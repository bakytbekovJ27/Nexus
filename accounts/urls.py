from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('edit/', views.edit_profile, name='edit_profile'),
    path('follow/<str:username>/', views.follow_toggle, name='follow_toggle'),
    path('friend/send/<str:username>/', views.send_friend_request, name='send_friend_request'),
    path('friend/accept/<str:username>/', views.accept_friend_request, name='accept_friend_request'),
    path('friend/remove/<str:username>/', views.remove_friend, name='remove_friend'),
    path('notifications/', views.notifications, name='notifications'),
    path('search/', views.search_users, name='search_users'),
    path('people/', views.people, name='people'),
]
