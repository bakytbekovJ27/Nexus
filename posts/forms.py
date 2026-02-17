from django import forms
from .models import Post, Comment


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'body', 'image']
        labels = {
            'title': 'Заголовок (необязательно)',
            'body': 'Что у вас нового?',
            'image': 'Изображение',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Заголовок...'}),
            'body': forms.Textarea(attrs={
                'class': 'form-input post-textarea',
                'placeholder': 'Поделитесь своими мыслями...',
                'rows': 4,
            }),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['comment_body']
        labels = {'comment_body': ''}
        widgets = {
            'comment_body': forms.Textarea(attrs={
                'class': 'form-input comment-input',
                'placeholder': 'Напишите комментарий...',
                'rows': 2,
            }),
        }
