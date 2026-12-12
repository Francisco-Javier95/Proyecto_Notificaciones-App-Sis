from datetime import date

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from .models import Alumnos, Registros


@csrf_exempt
@require_GET
def acceso_hoy_alumno(request, alumno_id):
    """
    GET /api/alumnos/<alumno_id>/acceso-hoy/

    Devuelve el PRIMER registro de entrada y el ÚLTIMO registro con salida
    del día de hoy. Si hay múltiples entradas/salidas (el alumno salió y
    volvió a entrar), se toma la primera entrada y la última salida.

    Respuesta:
      200 { "ok": true, "acceso": { hora_entrada, estado_entrada, hora_salida } }
      404 { "ok": false, "error": "Alumno no encontrado." }
    """
    hoy = date.today()

    if not Alumnos.objects.filter(alumno_id=alumno_id).exists():
        return JsonResponse(
            {'ok': False, 'error': 'Alumno no encontrado.'},
            status=404,
        )

    registros_hoy = (
        Registros.objects
        .filter(registro_alumno_id=alumno_id, registro_fecha=hoy)
        .order_by('registro_id')
    )

    if not registros_hoy.exists():
        return JsonResponse({'ok': True, 'acceso': {}}, status=200)

    # Primera fila con hora_entrada (la entrada más temprana del día)
    primera_entrada = (
        registros_hoy
        .filter(registro_hora_entrada__isnull=False)
        .order_by('registro_hora_entrada', 'registro_id')
        .first()
    )

    # Última fila con hora_salida (la salida más reciente del día)
    ultima_salida = (
        registros_hoy
        .filter(registro_hora_salida__isnull=False)
        .order_by('-registro_hora_salida', '-registro_id')
        .first()
    )

    hora_entrada = (
        primera_entrada.registro_hora_entrada.strftime('%H:%M')
        if primera_entrada and primera_entrada.registro_hora_entrada else None
    )
    hora_salida = (
        ultima_salida.registro_hora_salida.strftime('%H:%M')
        if ultima_salida and ultima_salida.registro_hora_salida else None
    )
    estado_entrada = (
        primera_entrada.registro_acceso if primera_entrada else None
    )

    return JsonResponse({
        'ok': True,
        'acceso': {
            'hora_entrada': hora_entrada,
            'estado_entrada': estado_entrada if hora_entrada else None,
            'hora_salida': hora_salida,
        },
    }, status=200)