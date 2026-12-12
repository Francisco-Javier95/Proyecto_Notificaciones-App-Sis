import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import transaction

from acceso.models import Usuarios, Alumnos
from acceso.serializers_auth import (
    validar_login_payload,
    validar_reset_payload,
)


def _error(mensaje, status=400, campo=None, errores=None):
    payload = {'ok': False, 'error': mensaje}
    if campo:
        payload['campo'] = campo
    if errores:
        payload['errores'] = errores
    return JsonResponse(payload, status=status)


def _parse_json(request):
    try:
        return json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


# ─────────────────────────────────────────────────────────────
# POST /api/auth/login/
# Body: { "correo": "...", "password": "..." }
# ─────────────────────────────────────────────────────────────
@csrf_exempt
@require_POST
def login_alumno(request):
    data = _parse_json(request)
    if data is None:
        return _error('JSON inválido.', status=400)

    try:
        datos = validar_login_payload(data)
    except ValidationError as e:
        return _error(
            'Datos inválidos.',
            status=422,
            errores=e.message_dict if hasattr(e, 'message_dict') else e.messages,
        )

    correo = datos['correo']
    password = datos['password']

    # 1) Buscar usuario
    try:
        usuario = Usuarios.objects.get(usuario_correo__iexact=correo)
    except Usuarios.DoesNotExist:
        return _error('Usuario no encontrado.', status=404, campo='correo')

    # 2) ¿Está activo?
    if not usuario.usuario_activo:
        return _error(
            'Usuario inactivo. Contacta al administrador.',
            status=403,
        )

    # 3) ¿Es estudiante?
    if usuario.usuario_privilegio_id != 4:
        return _error(
            'Esta aplicación es exclusiva para alumnos.',
            status=403,
        )

    # 4) Verificar contraseña (hash de Django)
    if not check_password(password, usuario.usuario_contrasenia):
        return _error('Contraseña incorrecta.', status=401, campo='password')

    # 5) Buscar alumno vinculado
    alumno = Alumnos.objects.select_related(
        'alumno_carrera', 'alumno_horario'
    ).filter(alumno_usuario=usuario).first()

    if alumno is None:
        return _error(
            'No existe un alumno vinculado a este usuario. '
            'Contacta al administrador.',
            status=404,
        )

    # 6) ¿Alumno activo?
    if (alumno.alumno_estado or '').lower() != 'activo':
        return _error(
            f'El alumno está en estado "{alumno.alumno_estado}". '
            'Contacta al administrador.',
            status=403,
        )

    # 7) Respuesta exitosa
    return JsonResponse({
        'ok': True,
        'mensaje': 'Inicio de sesión exitoso.',
        'token': _generar_token(usuario),   # ver más abajo
        'usuario': {
            'usuario_id': usuario.usuario_id,
            'nombre': usuario.usuario_nombre,
            'a_paterno': usuario.usuario_a_paterno,
            'a_materno': usuario.usuario_a_materno,
            'correo': usuario.usuario_correo,
        },
        'alumno': {
            'alumno_id': alumno.alumno_id,
            'nombre_completo': (
                f"{alumno.alumno_nombre} "
                f"{alumno.alumno_a_paterno} "
                f"{alumno.alumno_a_materno}"
            ).strip(),
            'matricula': alumno.alumno_matricula,
            'curp': alumno.alumno_curp,
            'foto': alumno.alumno_foto.url if alumno.alumno_foto else None,
            'grupo': alumno.alumno_grupo,
            'periodo': alumno.alumno_periodo,
            'carrera': (
                alumno.alumno_carrera.carrera_nombre
                if alumno.alumno_carrera else None
            ),
            'telefono_tutor': alumno.alumno_telefono,
            'estado': alumno.alumno_estado,
        },
    })


# ─────────────────────────────────────────────────────────────
# POST /api/auth/reset-password/
# Body: {
#   "correo": "...", "curp": "...", "matricula": "...",
#   "password": "...", "password2": "..."
# }
# ─────────────────────────────────────────────────────────────
@csrf_exempt
@require_POST
def reset_password_alumno(request):
    data = _parse_json(request)
    if data is None:
        return _error('JSON inválido.', status=400)

    try:
        datos = validar_reset_payload(data)
    except ValidationError as e:
        return _error(
            'Datos inválidos.',
            status=422,
            errores=e.message_dict if hasattr(e, 'message_dict') else e.messages,
        )

    correo = datos['correo']
    curp = datos['curp']
    matricula = datos['matricula']
    nueva_password = datos['password']

    # 1) Buscar usuario estudiante
    usuario = (
        Usuarios.objects
        .filter(usuario_correo__iexact=correo, usuario_privilegio_id=4)
        .first()
    )
    if usuario is None:
        # Mensaje genérico por seguridad
        return _error(
            'Los datos no coinciden con ningún alumno registrado.',
            status=404,
        )

    if not usuario.usuario_activo:
        return _error(
            'Usuario inactivo. Contacta al administrador.',
            status=403,
        )

    # 2) Buscar alumno y validar CURP + matrícula
    alumno = (
        Alumnos.objects
        .filter(
            alumno_usuario=usuario,
            alumno_curp__iexact=curp,
            alumno_matricula__iexact=matricula,
        )
        .first()
    )
    if alumno is None:
        # Mensaje genérico (no revelar cuál campo falló)
        return _error(
            'Los datos no coinciden con ningún alumno registrado.',
            status=404,
        )

    # 3) Actualizar contraseña con hash de Django
    try:
        with transaction.atomic():
            usuario.usuario_contrasenia = make_password(nueva_password)
            usuario.save(update_fields=['usuario_contrasenia'])

            # Sincronizar la credencial (opcional, para el panel admin)
            if alumno.alumno_credencial:
                cred = alumno.alumno_credencial
                # La credencial guarda la CURP en claro; no la tocamos aquí.
                # Si quieres que también se actualice, descomenta:
                # cred.creden_contrasenia = nueva_password
                # cred.save(update_fields=['creden_contrasenia'])
                pass

        return JsonResponse({
            'ok': True,
            'mensaje': 'Contraseña restablecida correctamente. '
                       'Ya puedes iniciar sesión.',
        })
    except Exception as e:
        return _error(
            f'Error al restablecer la contraseña: {e}',
            status=500,
        )


# ─────────────────────────────────────────────────────────────
# POST /api/auth/verificar-token/  (opcional, para validar sesión)
# ─────────────────────────────────────────────────────────────
@csrf_exempt
@require_POST
def verificar_token(request):
    """
    Body: { "token": "..." }
    En esta versión simple, el token es un base64 del usuario_id.
    Si más adelante usas JWT o DRF Token, aquí se valida.
    """
    data = _parse_json(request)
    if data is None or not data.get('token'):
        return _error('Token requerido.', status=400)

    import base64
    from django.core import signing
    try:
        payload = signing.loads(
            data['token'],
            salt='acceso.auth',
            max_age=60 * 60 * 24 * 7,   # 7 días
        )
    except signing.BadSignature:
        return _error('Token inválido o expirado.', status=401)

    usuario = Usuarios.objects.filter(
        usuario_id=payload.get('usuario_id'), usuario_activo=1
    ).first()
    if not usuario:
        return _error('Usuario no válido.', status=401)

    return JsonResponse({'ok': True, 'usuario_id': usuario.usuario_id})


# ─────────────────────────────────────────────────────────────
# Generación de token (simple, firmado con SECRET_KEY de Django)
# ─────────────────────────────────────────────────────────────
def _generar_token(usuario):
    from django.core import signing
    return signing.dumps(
        {'usuario_id': usuario.usuario_id, 'correo': usuario.usuario_correo},
        salt='acceso.auth',
    )