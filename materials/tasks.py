from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from materials.models import Course
from users.models import Subscription, User


@shared_task
def send_course_update_emails(course_id):
    """Принимает id Курса, отправляет электронное письмо пользователям, которые подписаны на этот курс"""
    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return 0

    # Получаем список пользователей, подписанных на курс, достаем список их адресов
    mailers_list = []
    subscription_users = Subscription.objects.filter(course_id=course_id)
    for user in subscription_users:
        mailers_list.append(user.user.email)

    message = f" В курс {course.name}, на который вы подписаны, внесены изменения"
    sent_count = 0

    for user_email in mailers_list:
        sent_count += send_mail(
            subject="Изменения в вашем курсе",
            message=message,
            from_email=None,
            recipient_list=[user_email],
        )
    return sent_count


@shared_task
def kick_user_no_active_month():
    """Деактивирует пользователей, которые не входили более 30 дней."""
    cutoff = timezone.now() - timedelta(days=30)

    return User.objects.filter(
        is_active=True,
        is_superuser=False,
        last_login__lt=cutoff,
    ).update(is_active=False)
