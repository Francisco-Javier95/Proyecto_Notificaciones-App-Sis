from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from .models import Alumnos


# Mapeo de días → (campo_entrada, campo_salida, etiqueta)
DIAS_HORARIO = [
    ('LUNES',     'horario_en_horario_l',  'horario_sa_horario_l'),
    ('MARTES',    'horario_en_horario_m',  'horario_sa_horario_m'),
    ('MIÉRCOLES', 'horario_en_horario_mi', 'horario_sa_horario_mi'),
    ('JUEVES',    'horario_en_horario_j',  'horario_sa_horario_j'),
    ('VIERNES',   'horario_en_horario_v',  'horario_sa_horario_v'),
]


def _fmt_hora(t):
    """Devuelve 'HH:MM' o None si la hora es None."""
    return t.strftime('%H:%M') if t else None


@csrf_exempt
@require_GET
def horario_alumno(request, alumno_id):
    """
    GET /api/alumnos/<alumno_id>/horario/

    Devuelve la carrera, grado (periodo), grupo y la tabla de
    entradas/salidas de Lunes a Viernes del horario del alumno.
    """
    alumno = (
        Alumnos.objects
        .select_related('alumno_carrera', 'alumno_horario')
        .filter(alumno_id=alumno_id)
        .first()
    )

    if alumno is None:
        return JsonResponse(
            {'ok': False, 'error': 'Alumno no encontrado.'},
            status=404,
        )

    horario = alumno.alumno_horario
    if horario is None:
        return JsonResponse(
            {'ok': False, 'error': 'El alumno no tiene un horario asignado.'},
            status=404,
        )

    # Construimos la lista de días con entrada/salida
    dias = []
    for etiqueta, campo_en, campo_sa in DIAS_HORARIO:
        dias.append({
            'dia': etiqueta,
            'entrada': _fmt_hora(getattr(horario, campo_en)),
            'salida': _fmt_hora(getattr(horario, campo_sa)),
        })

    return JsonResponse({
        'ok': True,
        'horario': {
            'horario_id': horario.horario_id,
            'horario_nombre': horario.horario_nombre,
            'carrera': (
                alumno.alumno_carrera.carrera_nombre
                if alumno.alumno_carrera else None
            ),
            'grado': alumno.alumno_periodo,
            'grupo': alumno.alumno_grupo,
            'tolerancia_min': horario.horario_tolerancia,
            'retardo_min': horario.horario_retardo,
            'dias': dias,
        },
    })