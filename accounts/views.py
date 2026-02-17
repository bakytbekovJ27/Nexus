from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import CustomUser, Friendship, Follower, Notification
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ProfileEditForm


def register(request):
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('feed')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('feed')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def profile(request, username):
    user = get_object_or_404(CustomUser, username=username)
    posts = user.post_set.all().order_by('-created_at')
    is_following = Follower.objects.filter(
        follower=request.user, following=user
    ).exists()
    friend_request_sent = Friendship.objects.filter(
        from_user=request.user, to_user=user, accepted=False
    ).exists()
    are_friends = Friendship.objects.filter(
        Q(from_user=request.user, to_user=user, accepted=True) |
        Q(from_user=user, to_user=request.user, accepted=True)
    ).exists()
    friend_request_received = Friendship.objects.filter(
        from_user=user, to_user=request.user, accepted=False
    ).exists()
    context = {
        'profile_user': user,
        'posts': posts,
        'is_following': is_following,
        'friend_request_sent': friend_request_sent,
        'are_friends': are_friends,
        'friend_request_received': friend_request_received,
        'followers_count': user.get_followers_count(),
        'following_count': user.get_following_count(),
        'posts_count': user.get_posts_count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})


@login_required
def follow_toggle(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target == request.user:
        return JsonResponse({'error': 'Нельзя подписаться на себя'}, status=400)
    follower_obj, created = Follower.objects.get_or_create(
        follower=request.user, following=target
    )
    if not created:
        follower_obj.delete()
        is_following = False
    else:
        is_following = True
        Notification.objects.create(
            user=target,
            sender=request.user,
            notification_type='follow',
            message=f'{request.user.username} подписался на вас',
            link=f'/accounts/profile/{request.user.username}/'
        )
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'is_following': is_following,
            'followers_count': target.get_followers_count()
        })
    return redirect('profile', username=username)


@login_required
def send_friend_request(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target == request.user:
        messages.error(request, 'Нельзя добавить себя в друзья')
        return redirect('profile', username=username)
    friendship, created = Friendship.objects.get_or_create(
        from_user=request.user, to_user=target
    )
    if created:
        Notification.objects.create(
            user=target,
            sender=request.user,
            notification_type='friend_request',
            message=f'{request.user.username} отправил вам заявку в друзья',
            link=f'/accounts/profile/{request.user.username}/'
        )
        messages.success(request, 'Заявка отправлена!')
    return redirect('profile', username=username)


@login_required
def accept_friend_request(request, username):
    sender = get_object_or_404(CustomUser, username=username)
    friendship = get_object_or_404(Friendship, from_user=sender, to_user=request.user)
    friendship.accepted = True
    friendship.save()
    Notification.objects.create(
        user=sender,
        sender=request.user,
        notification_type='friend_accept',
        message=f'{request.user.username} принял вашу заявку в друзья',
        link=f'/accounts/profile/{request.user.username}/'
    )
    messages.success(request, f'Вы теперь друзья с {sender.username}!')
    return redirect('profile', username=username)


@login_required
def remove_friend(request, username):
    target = get_object_or_404(CustomUser, username=username)
    Friendship.objects.filter(
        Q(from_user=request.user, to_user=target) |
        Q(from_user=target, to_user=request.user)
    ).delete()
    messages.info(request, 'Пользователь удалён из друзей')
    return redirect('profile', username=username)


@login_required
def notifications(request):
    notifs = request.user.notifications.all()
    notifs.filter(read=False).update(read=True)
    return render(request, 'accounts/notifications.html', {'notifications': notifs})


@login_required
def search_users(request):
    q = request.GET.get('q', '')
    users = CustomUser.objects.filter(
        Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
    ).exclude(pk=request.user.pk) if q else CustomUser.objects.none()
    return render(request, 'accounts/search.html', {'users': users, 'query': q})


@login_required
def people(request):
    users = CustomUser.objects.exclude(pk=request.user.pk).order_by('-date_joined')[:50]
    following_ids = request.user.following.values_list('following_id', flat=True)
    return render(request, 'accounts/people.html', {'users': users, 'following_ids': following_ids})
