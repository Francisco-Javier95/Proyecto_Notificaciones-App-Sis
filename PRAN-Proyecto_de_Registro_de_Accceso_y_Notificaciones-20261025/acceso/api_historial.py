from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from .models import Alumnos, Registros


@csrf_exempt
@require_GET
def historial_accesos_alumno(request, alumno_id):
    """..."""
    try:
        limite = int(request.GET.get('limite', 20))
    except (TypeError, ValueError):
        limite = 20
    limite = max(1, min(limite, 100))

    if not Alumnos.objects.filter(alumno_id=alumno_id).exists():
        return JsonResponse(
            {'ok': False, 'error': 'Alumno no encontrado.'},
            status=404,
        )

    qs = (
        Registros.objects
        .filter(registro_alumno_id=alumno_id)
        .order_by('-registro_fecha', '-registro_id')[:limite]
    )

    accesos = [
        {
            'registro_id': r.registro_id,
            'fecha': r.registro_fecha.strftime('%Y-%m-%d'),
            'hora_entrada': (
                r.registro_hora_entrada.strftime('%H:%M')
                if r.registro_hora_entrada else None
            ),
            'hora_salida': (
                r.registro_hora_salida.strftime('%H:%M')
                if r.registro_hora_salida else None
            ),
            'estado': r.registro_acceso,
        }
        for r in qs
    ]

    return JsonResponse({'ok': True, 'accesos': accesos}, status=200)