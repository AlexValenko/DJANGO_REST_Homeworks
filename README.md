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