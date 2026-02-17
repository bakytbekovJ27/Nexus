from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from accounts.models import Notification
from .models import Post, Comment, Like
from .forms import PostForm, CommentForm


@login_required
def feed(request):
    # Show posts from followed users + own posts
    following_ids = request.user.following.values_list('following_id', flat=True)
    posts = Post.objects.filter(
        author_id__in=list(following_ids) + [request.user.pk]
    ).select_related('author').prefetch_related('likes', 'comments')
    form = PostForm()
    liked_post_ids = set(
        Like.objects.filter(user=request.user).values_list('post_id', flat=True)
    )
    return render(request, 'posts/feed.html', {
        'posts': posts,
        'form': form,
        'liked_post_ids': liked_post_ids,
    })


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Пост опубликован!')
            return redirect('feed')
    return redirect('feed')


@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.select_related('author').all()
    comment_form = CommentForm()
    is_liked = post.is_liked_by(request.user)
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            if post.author != request.user:
                Notification.objects.create(
                    user=post.author,
                    sender=request.user,
                    notification_type='comment',
                    message=f'{request.user.username} прокомментировал ваш пост',
                    link=f'/posts/{post.pk}/'
                )
            return redirect('post_detail', pk=pk)
    return render(request, 'posts/post_detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
    })


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.info(request, 'Пост удалён')
    return redirect('feed')


@login_required
def like_toggle(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
        is_liked = False
    else:
        is_liked = True
        if post.author != request.user:
            Notification.objects.create(
                user=post.author,
                sender=request.user,
                notification_type='like',
                message=f'{request.user.username} оценил ваш пост',
                link=f'/posts/{post.pk}/'
            )
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'is_liked': is_liked,
            'likes_count': post.get_likes_count()
        })
    return redirect(request.META.get('HTTP_REFERER', 'feed'))


@login_required
def explore(request):
    posts = Post.objects.select_related('author').prefetch_related('likes', 'comments').all()
    liked_post_ids = set(
        Like.objects.filter(user=request.user).values_list('post_id', flat=True)
    )
    return render(request, 'posts/explore.html', {
        'posts': posts,
        'liked_post_ids': liked_post_ids,
    })
