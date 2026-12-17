# Blog (Django)

Учебный проект «Блог» на Django (самостоятельная работа №2).

## Возможности

- Публичный список публикаций на главной странице (новые сверху)
- Регистрация, вход и выход пользователей (выход — только POST)
- Создание и редактирование публикаций (только для авторизованных)
- Редактировать запись может только её автор (проверка на стороне сервера)
- Административный интерфейс для управления публикациями
- Оформление через `django-bootstrap4`

## Стек

- Python 3.12 (в Docker) / совместимо с Python 3.9+
- Django 4.2
- django-bootstrap4
- Gunicorn
- WhiteNoise
- SQLite (файл БД хранится в Docker volume)

## Структура

- `blog/` — настройки Django-проекта
- `blogs/` — приложение блога (модель `BlogPost`, формы, представления, шаблоны, тесты)
- `users/` — регистрация и шаблоны входа
- `Dockerfile`, `compose.yaml` — запуск через Docker Compose

## Переменные окружения

Создайте файл `.env` (не коммитить в Git) на основе `.env.example`:

| Переменная | Назначение | Пример |
|---|---|---|
| `DJANGO_SECRET_KEY` | Секретный ключ Django (длинная случайная строка) | `замените-на-секретный-ключ` |
| `DJANGO_DEBUG` | Режим отладки (`True`/`False`) | `False` |
| `DJANGO_ALLOWED_HOSTS` | Разрешённые хосты через запятую | `192.168.1.11,localhost,127.0.0.1` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Доверенные origins для CSRF (с портом/схемой) | `http://192.168.1.11:20010` |
| `DJANGO_USE_HTTPS` | Включить HTTPS-настройки (`True` на домене с HTTPS) | `False` |
| `SQLITE_PATH` | Путь к файлу SQLite внутри контейнера | `/app/data/db.sqlite3` |
| `APP_BIND_IP` | IP привязки порта (на сервере — `0.0.0.0`) | `0.0.0.0` |
| `APP_PORT` | Внешний порт приложения (первый порт диапазона проекта) | `20010` |

## Локальный запуск (без Docker)

```bash
python -m venv ll_env
source ll_env/bin/activate  # Windows: ll_env\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # при необходимости отредактируйте
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Откройте http://127.0.0.1:8000/

## Запуск через Docker Compose

1. Создайте `.env` на основе `.env.example` и задайте значения.
2. Запустите:

```bash
docker compose up -d --build
```

3. Создайте суперпользователя (один раз):

```bash
docker compose exec web python manage.py createsuperuser
```

4. Откройте приложение: `http://<IP>:<APP_PORT>/`

## Развёртывание на учебном сервере (кратко)

> Выполняйте команды из своего каталога проекта. Не запускайте `docker compose` в чужих каталогах.

1. Подключитесь к серверу и создайте проект (имя должно начинаться с вашей фамилии латиницей):

```bash
ssh student@192.168.1.11
newproject <фамилия>-blog
```

Команда покажет каталог проекта и диапазон портов. Используйте **первый порт** диапазона как `APP_PORT`.

2. Загрузите код в каталог проекта (публичный репозиторий):

```bash
cd ~/projects/<фамилия>-blog
git init -q
git remote add origin <URL_ВАШЕГО_РЕПОЗИТОРИЯ>
git pull origin HEAD
```

3. Отредактируйте `.env` (файл уже создан командой `newproject`): добавьте/проверьте переменные Django и порт:

```dotenv
DJANGO_SECRET_KEY=<длинный-случайный-секретный-ключ>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=192.168.1.11,localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://192.168.1.11:<APP_PORT>
DJANGO_USE_HTTPS=False
SQLITE_PATH=/app/data/db.sqlite3
APP_BIND_IP=0.0.0.0
APP_PORT=<APP_PORT>
```

4. Запустите:

```bash
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 web
```

5. Создайте администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

6. Проверьте в браузере: `http://192.168.1.11:<APP_PORT>/`

## Обновление на сервере

```bash
cd ~/projects/<фамилия>-blog
git pull origin HEAD
docker compose up -d --build
```

Миграции применяются автоматически при старте контейнера. База данных хранится в Docker volume `sqlite_data`.

## Тесты

```bash
python manage.py test
```

Тесты проверяют порядок публикаций, пустое состояние, публичное чтение, защиту создания/редактирования, назначение автора, регистрацию и выход только через POST.
