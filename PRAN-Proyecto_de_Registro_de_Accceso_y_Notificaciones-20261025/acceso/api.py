import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from acceso.services.lector_nfc import procesar_lectura_nfc


@csrf_exempt
@require_POST
def recibir_lectura_nfc(request):
    """
    Body JSON esperado: {"codigo": "20252DSM022"}
    Respuesta: { acceso, movimiento, alumno_nombre, codigo, mensaje: [3 líneas] }
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'JSON inválido'}, status=400)

    codigo = (payload.get('codigo') or '').strip()
    if not codigo:
        return JsonResponse({'ok': False, 'error': 'Código vacío'}, status=400)

    resultado = procesar_lectura_nfc(codigo, canal='nfc')
    resultado['ok'] = True
    return JsonResponse(resultado)