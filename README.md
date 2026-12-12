# DJANGO_REST_Homeworks
Домашние задания по DJANGO_REST


Для запуска проекта на Windows:
1. Запустить redis-server.exe (использована версия 8.10.2 версия 3 точно не сработает)
и проверить его работоспособность (в redis-cli PING -- > PONG)
2. Запустить Worker в отдельном терминале
poetry run celery -A config worker --loglevel=INFO --pool=solo
3. Запустить планировщик в отдельном терминале
poetry run celery -A config beat --loglevel=INFO
4. Запустить сервер
python manage.py runserver

## Запуск проекта в Docker

1. Установите Docker Desktop и запустите его.
2. Скопируйте `.env.example` из директории config/ в корень проекта и переименуйте в `.env`. 
3. Заполните поля `SECRET_KEY` и `DB_PASSWORD`. Stripe и почта для обычного локального запуска не обязательны.
4. Откройте терминал в корне проекта и выполните:

   ```bash
   docker compose up --build
   ```

   Compose соберет образ приложения и запустит Django, PostgreSQL, Redis, Celery worker и Celery Beat. Django применит миграции при старте.
5. Сервер будет выводить информацию о запуске и писать логи в терминал.
