from django.core.management.base import BaseCommand
from acceso.models import Alumnos
from acceso.services.horario_alumno import actualizar_horario_alumno


class Command(BaseCommand):
    help = 'Recalcula el horario asignado a todos los alumnos activos.'

    def handle(self, *args, **options):
        alumnos = Alumnos.objects.filter(alumno_estado='Activo')
        total = 0
        for alumno in alumnos:
            if actualizar_horario_alumno(alumno):
                total += 1
        self.stdout.write(self.style.SUCCESS(
            f'Horarios actualizados: {total} de {alumnos.count()} alumnos.'
        ))