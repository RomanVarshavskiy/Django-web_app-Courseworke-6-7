from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from mailing.models import Mailing, OnDemandSend, Attempt
from django.core.mail import send_mail
from django.conf import settings

class Command(BaseCommand):
    help = "Ручной запуск рассылки по ее ID"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int)
        parser.add_argument("--note", type=str, default="Запуск из CLI")

    def handle(self, *args, **options):
        mailing_id = options["mailing_id"]
        note = options["note"]
        try:
            mailing = Mailing.objects.get(pk=mailing_id)
        except Mailing.DoesNotExist:
            raise CommandError(f"Mailing id={mailing_id} не найден")

        ondemand = OnDemandSend.objects.create(
            mailing=mailing,
            initiated_by="cli",
            note=note,
        )
        try:
            ondemand.full_clean()
            ondemand.mark_started()
            message_obj = mailing.message
            recipients = list(mailing.recipients.all())
            success = True
            error_text = ""

            for r in recipients:
                try:
                    send_mail(
                        subject=message_obj.subject if hasattr(message_obj, "subject") else (str(message_obj) or "Сообщение"),
                        message=getattr(message_obj, "body", "") or str(message_obj),
                        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
                        recipient_list=[r.email],
                        fail_silently=False,
                    )
                    Attempt.objects.create(
                        status=Attempt.Status.SUCCESS,
                        server_response="OK",
                        mailing=mailing,
                        recipient=r,
                        message=message_obj,
                    )
                except Exception as e:
                    success = False
                    Attempt.objects.create(
                        status=Attempt.Status.UNSUCCESS,
                        server_response=str(e),
                        mailing=mailing,
                        recipient=r,
                        message=message_obj,
                    )
                    error_text = error_text or str(e)

            ondemand.mark_finished(success=success, error_text=error_text)
            if success:
                self.stdout.write(self.style.SUCCESS("Рассылка отправлена"))
            else:
                self.stdout.write(self.style.WARNING(f"Отправка с ошибками: {error_text}"))
        except Exception as e:
            ondemand.mark_finished(success=False, error_text=str(e))
            raise CommandError(f"Не удалось выполнить отправку: {e}")