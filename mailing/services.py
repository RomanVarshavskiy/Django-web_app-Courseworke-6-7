import logging
from typing import Iterable

from django.core.cache import cache
from django.core.mail import send_mail
from django.utils import timezone

from config.settings import CACHE_ENABLED, DEFAULT_FROM_EMAIL
from mailing.models import Attempt, Mailing, Recipient

logger = logging.getLogger(__name__)


def get_recipients_from_cache() -> Iterable[Recipient]:
    """Получает данные по получателям из кэша, если кэш пустой, получает данные из БД"""
    if not CACHE_ENABLED:
        return Recipient.objects.all()
    key = "recipients_list"
    recipients = cache.get(key)
    if recipients is not None:
        return recipients
    recipients = Recipient.objects.all()
    cache.set(key, recipients)
    return recipients


def send_mailing(mailing: Mailing, source: str) -> tuple[bool, str]:
    """
    Выполняет отправку рассылки всем получателям.
    Args:
        mailing: Объект рассылки.
        source: Источник запуска.

    Returns:
        tuple: (success: bool, error_text: str)
    """
    logger.info(f"Запуск рассылки ID: {mailing.id} ({mailing.message.theme}). Источник: {source}")

    recipients = list(mailing.recipients.all())
    success = True
    error_text = ""

    mailing.status = Mailing.Status.RUNNING
    mailing.end_send = timezone.now()
    mailing.save(update_fields=["status", "end_send"])

    for r in recipients:
        try:
            send_mail(
                subject=mailing.message.theme,
                message=mailing.message.body,
                from_email=DEFAULT_FROM_EMAIL,
                recipient_list=[r.email],
                fail_silently=False,
            )
            Attempt.objects.create(
                status=Attempt.Status.SUCCESS,
                attempted_at=timezone.now(),
                server_response="OK",
                mailing=mailing,
                recipient=r,
                message=mailing.message,
                source=source,
            )
            logger.info(f"Письмо отправлено получателю {r.email} (Рассылка {mailing.id})")
        except Exception as e:
            success = False
            Attempt.objects.create(
                status=Attempt.Status.UNSUCCESS,
                attempted_at=timezone.now(),
                server_response=str(e),
                mailing=mailing,
                recipient=r,
                message=mailing.message,
                source=source,
            )
            error_text = error_text or str(e)
            logger.error(f"Ошибка отправки получателю {r.email} (Рассылка {mailing.id}): {e}")

    if success:
        logger.info(f"Рассылка ID: {mailing.id} завершена успешно.")
    else:
        logger.warning(f"Рассылка ID: {mailing.id} завершена с ошибками.")

    return success, error_text
