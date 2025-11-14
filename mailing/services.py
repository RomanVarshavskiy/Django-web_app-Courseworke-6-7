from django.core.cache import cache

from mailing.models import Recipient
from config.settings import CACHE_ENABLED


def get_recipients_from_cache():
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

# def get_category_products(category_id):
#     return Product.objects.filter(category__id=category_id)