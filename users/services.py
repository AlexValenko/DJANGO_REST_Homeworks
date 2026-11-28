import logging

import stripe
from django.conf import settings
from rest_framework import status
from rest_framework.exceptions import APIException

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_API_KEY


class StripeServiceError(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Не удалось выполнить запрос к платёжному сервису."
    default_code = "stripe_service_error"


def create_stripe_price(amount, course_name):
    """Создает цену в Stripe."""

    try:
        price = stripe.Price.create(
            currency="usd",
            unit_amount=int(amount * 100),
            product_data={"name": course_name},
        )
        return price
    except stripe.StripeError as exc:
        logger.exception("Не удалось создать цену в Stripe.")
        raise StripeServiceError() from exc


def create_stripe_sessions(price):
    """Создание сессии в Srtipe"""
    try:
        session = stripe.checkout.Session.create(
            success_url=settings.STRIPE_SUCCESS_URL,
            line_items=[{"price": price.id, "quantity": 1}],
            mode="payment",
        )
        return session.id, session.url
    except stripe.StripeError as exc:
        logger.exception("Не удалось создать сессию в Stripe.")
        raise StripeServiceError() from exc


def get_payment_status(session_id):
    """Проверяет статус оплаты по id сессии"""

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        return session.payment_status

    except stripe.StripeError as exc:
        logger.exception("Не удалось проверить статус оплаты в Stripe.")
        raise StripeServiceError() from exc
