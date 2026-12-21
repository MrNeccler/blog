# На полях

В ленте сначала идут новые публикации. Читать можно без регистрации. После входа автор создаёт записи на /posts/new/ и меняет только свои. В /admin/ есть поиск по тексту и заголовку, фильтры по дате и автору. Для проверки добавьте через раздел Blog posts три публикации с разными заголовками. Тест test_admin_entries повторяет эту операцию в тестовой базе.

## Локальный запуск

Нужны Python 3.12 и pip. В каталоге с manage.py создайте отдельное окружение.

```sh
python -m venv .venv
```

В Windows (cmd) выполните `.venv\Scripts\activate.bat`, в Linux или macOS — `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py test
python manage.py createsuperuser
python manage.py runserver
```

Откройте http://127.0.0.1:8000/ или /admin/. Регистрируйте обычных пользователей на /users/register/. Проверяйте права в двух разных профилях браузера. Выход выполняется кнопкой через POST. В локальном режиме временный ключ меняется при перезапуске.

## Учебный сервер

Из сети колледжа подключитесь к выданной учётной записи по SSH. Замените SURNAME своей фамилией латиницей, USERNAME — владельцем репозитория. При необходимости измените адрес репозитория. Используйте только свою папку.

```sh
newproject SURNAME-blog
cd ~/projects/SURNAME-blog
git init
git remote add origin https://github.com/USERNAME/blog.git
git pull origin HEAD
python3 -c "import secrets; print(secrets.token_urlsafe(55))"
nano .env
```

Сохраните выданный APP_PORT. В примере замените PORT в двух местах первым портом своего диапазона. Вместо RANDOM вставьте результат генерации ключа. Файл .env читает Docker Compose, локальный manage.py использует переменные процесса.

```dotenv
DJANGO_SECRET_KEY=RANDOM
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=192.168.1.11,localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://192.168.1.11:PORT
DJANGO_USE_HTTPS=False
SQLITE_PATH=/app/data/db.sqlite3
APP_BIND_IP=0.0.0.0
APP_PORT=PORT
```

DJANGO_SECRET_KEY подписывает данные сеанса. В контейнере отладка отключена. ALLOWED_HOSTS ограничивает имена хоста, CSRF_TRUSTED_ORIGINS задаёт доверенные источники форм. Для HTTPS включите DJANGO_USE_HTTPS и обновите адрес источника. APP_BIND_IP и APP_PORT задают сетевой интерфейс и порт публикации. Для локального Docker используйте 127.0.0.1 и свободный порт, исправьте адрес источника. SQLite хранится в отдельном томе по SQLITE_PATH.

```sh
docker compose up -d --build
docker compose ps
docker compose logs --tail=40 web
docker compose exec web python manage.py test
docker compose exec web python manage.py createsuperuser
```

При старте автоматически применяются миграции и собирается статика. Gunicorn запускает один процесс с четырьмя потоками. Проверьте http://192.168.1.11:PORT/ из учебной сети. Создайте тестовые данные заново. Для обновления выполните `git pull origin HEAD` и `docker compose up -d --build`. Для остановки — `docker compose down` без удаления тома.

## Структура

- `blog/` — настройки и корневые маршруты Django 5.2.
- `blogs/` — модели, формы, представления, миграции и тесты.
- `users/` — регистрация, вход и выход.
- `templates/` — адаптивные страницы с django-bootstrap4. Для загрузки стилей Bootstrap нужен интернет.

Не публикуйте .env, пароли, локальную базу или виртуальное окружение.

## Облачная демонстрация

На Render выберите New → Blueprint и этот репозиторий. Файл render.yaml задаёт бесплатный веб-сервис Docker. Для DATABASE_URL укажите строку подключения к отдельной PostgreSQL в Neon (Direct connection, с TLS). У каждого проекта должна быть своя пустая база. Храните строку подключения только в настройках сервиса. Ключ Django создаётся при развёртывании.

При запуске контейнера start-web.sh выполняет миграции и сборку статики. Render передаёт порт и имя хоста. Откройте выданный HTTPS-адрес, зарегистрируйтесь и проверьте данные после перезапуска. Первый ответ после простоя может занять время. Без DATABASE_URL вне Render проект по-прежнему использует SQLite. Облачная демонстрация не переносит данные с личного компьютера и не заменяет развёртывание в сети колледжа.

### Vercel Hobby

Импортируйте репозиторий как проект Django с корневым каталогом в папке manage.py. В настройках Production задайте DATABASE_URL (прямое подключение Neon) и отдельный случайный DJANGO_SECRET_KEY. Оставьте включёнными системные переменные Vercel для доменов приложения. Для собственного домена дополните DJANGO_ALLOWED_HOSTS и DJANGO_CSRF_TRUSTED_ORIGINS. Сборка применяет миграции. Не подключайте базу Production к сборкам из непроверенных веток.
