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
2. В корне проекта скопируйте `.env.example` в `.env`. При желании замените `SECRET_KEY` и `DB_PASSWORD`. Stripe и почта для обычного локального запуска не обязательны.
3. Откройте терминал в корне проекта и выполните:

   ```bash
   docker compose up --build
   ```

   Compose соберет образ приложения и запустит Django, PostgreSQL, Redis, Celery worker и Celery Beat. Django применит миграции при старте.
4. Откройте `http://127.0.0.1:8000/swagger/`.
5. Остановка: `Ctrl+C`. Чтобы остановить и удалить контейнеры и сеть, выполните `docker compose down`. Данные PostgreSQL и Redis хранятся в Docker volumes и при обычном `down` сохраняются.

Полезные команды:

- `docker compose ps` — состояние сервисов.
- `docker compose logs -f web` — логи Django.
- `docker compose exec web python manage.py createsuperuser` — создать администратора.
- `docker compose down -v` — удалить также volumes с данными базы и Redis.
