from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    bio = models.TextField(blank=True, null=True, verbose_name='О себе')
    profile_picture = models.ImageField(
        upload_to='profiles/', null=True, blank=True, verbose_name='Аватар'
    )
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    location = models.CharField(max_length=100, blank=True, verbose_name='Город')
    website = models.URLField(blank=True, verbose_name='Сайт')

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username

    def get_followers_count(self):
        return self.followers.count()

    def get_following_count(self):
        return self.following.count()

    def get_posts_count(self):
        return self.post_set.count()


class Friendship(models.Model):
    from_user = models.ForeignKey(
        CustomUser, related_name='sent_requests', on_delete=models.CASCADE
    )
    to_user = models.ForeignKey(
        CustomUser, related_name='received_requests', on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    accepted = models.BooleanField(default=False)

    class Meta:
        unique_together = ('from_user', 'to_user')
        verbose_name = 'Заявка в друзья'
        verbose_name_plural = 'Заявки в друзья'

    def __str__(self):
        return f'{self.from_user} → {self.to_user} ({"принята" if self.accepted else "ожидание"})'


class Follower(models.Model):
    following = models.ForeignKey(
        CustomUser, related_name='followers', on_delete=models.CASCADE
    )
    follower = models.ForeignKey(
        CustomUser, related_name='following', on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('following', 'follower')
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'

    def __str__(self):
        return f'{self.follower} подписан на {self.following}'


class Notification(models.Model):
    TYPES = (
        ('like', '❤️ Лайк'),
        ('comment', '💬 Комментарий'),
        ('follow', '👤 Подписка'),
        ('friend_request', '🤝 Заявка в друзья'),
        ('friend_accept', '✅ Принята заявка'),
    )
    user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='notifications'
    )
    sender = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='sent_notifications',
        null=True, blank=True
    )
    notification_type = models.CharField(max_length=20, choices=TYPES)
    message = models.TextField()
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'

    def __str__(self):
        return f'[{self.notification_type}] для {self.user}'
