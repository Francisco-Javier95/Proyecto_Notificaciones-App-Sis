from django.core.management.base import BaseCommand
from acceso.services.notificaciones import enviar_pendientes


class Command(BaseCommand):
    help = 'Envía las notificaciones pendientes por WhatsApp.'

    def handle(self, *args, **options):
        enviadas = enviar_pendientes()
        self.stdout.write(self.style.SUCCESS(f'Enviadas: {enviadas}'))