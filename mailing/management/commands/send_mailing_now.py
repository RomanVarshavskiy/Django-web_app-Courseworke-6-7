from django.core.management.base import BaseCommand, CommandError

from mailing.models import Attempt, Mailing
from mailing.services import send_mailing


class Command(BaseCommand):
    help = "Ручной запуск рассылки по ее ID"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int)

    def handle(self, *args, **options):
        mailing_id = options["mailing_id"]

        try:
            mailing = Mailing.objects.get(pk=mailing_id)
        except Mailing.DoesNotExist:
            raise CommandError(f"Mailing id={mailing_id} не найден")

        try:
            success_flag, error_text = send_mailing(mailing, Attempt.Source.CONSOLE)

            if success_flag:
                self.stdout.write(self.style.SUCCESS("Рассылка отправлена"))
            else:
                self.stdout.write(self.style.WARNING(f"Отправка с ошибками: {error_text}"))
        except Exception as e:
            raise CommandError(f"Не удалось выполнить отправку: {e}")
