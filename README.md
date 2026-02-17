# Nexus — Django Social Network

Полнофункциональная социальная сеть, построенная на Django по ТЗ из PDF.

## Функциональность

- ✅ Регистрация и авторизация (кастомная модель `CustomUser`)
- ✅ Профили пользователей с аватаром, биографией, локацией
- ✅ Посты с изображениями (создание, удаление)
- ✅ Комментарии к постам
- ✅ Лайки (с AJAX, без перезагрузки страницы)
- ✅ Система подписок (follower/following)
- ✅ Система друзей (отправить/принять/отклонить заявку)
- ✅ Уведомления (лайки, комментарии, подписки, заявки)
- ✅ Лента из постов подписок
- ✅ Обзор всех постов
- ✅ Поиск пользователей
- ✅ Страница «Люди» с рекомендациями

## Стек

- **Python 3.10+**
- **Django 4.2**
- **SQLite** (можно заменить на PostgreSQL)
- **Pillow** (обработка изображений)

## Запуск

```bash
# 1. Клонируйте / распакуйте проект
cd socialnet

# 2. Создайте и активируйте виртуальное окружение
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Примените миграции
python manage.py makemigrations accounts posts
python manage.py migrate

# 5. Создайте суперпользователя (опционально)
python manage.py createsuperuser

# 6. Запустите сервер разработки
python manage.py runserver
```

Откройте http://127.0.0.1:8000 — готово!

## Структура проекта

```
socialnet/
├── manage.py
├── requirements.txt
├── socialnet/              # Настройки проекта
│   ├── settings.py
│   └── urls.py
├── accounts/               # Приложение: пользователи
│   ├── models.py           # CustomUser, Friendship, Follower, Notification
│   ├── views.py            # Регистрация, профиль, подписки, друзья
│   ├── forms.py
│   └── urls.py
├── posts/                  # Приложение: контент
│   ├── models.py           # Post, Comment, Like
│   ├── views.py            # Лента, создание, лайки, комментарии
│   ├── forms.py
│   └── urls.py
└── templates/              # HTML шаблоны
    ├── base.html           # Базовый шаблон с sidebar-навигацией
    ├── accounts/
    └── posts/
```

## Основные URL

| URL | Описание |
|-----|----------|
| `/` | Лента постов |
| `/explore/` | Все посты |
| `/accounts/register/` | Регистрация |
| `/accounts/login/` | Вход |
| `/accounts/profile/<username>/` | Профиль пользователя |
| `/accounts/people/` | Все пользователи |
| `/accounts/search/?q=...` | Поиск |
| `/accounts/notifications/` | Уведомления |
| `/admin/` | Панель администратора |

## Дизайн

Тёмная тема в стиле editorial с акцентом на типографику.
- Шрифты: **Syne** (заголовки) + **DM Sans** (текст)
- Цветовая схема: тёмный фон `#0a0a0f` + фиолетовый акцент `#7c6af5`
- Анимации: плавное появление постов, hover-эффекты
