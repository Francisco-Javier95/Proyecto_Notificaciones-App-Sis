from datetime import datetime, time
from venv import logger
from django.db import transaction
from django.utils import timezone

from acceso.models import (
    Alumnos, Credenciales, Horarios, Registros, Notificaciones,
)


# ─────────────────────────────────────────────────────────────
# Utilidades
# ─────────────────────────────────────────────────────────────
def _hora_entrada_del_dia(horario, weekday):
    """weekday: 0=lunes ... 4=viernes. None si no hay horario ese día."""
    mapa = {
        0: horario.horario_en_horario_l,
        1: horario.horario_en_horario_m,
        2: horario.horario_en_horario_mi,
        3: horario.horario_en_horario_j,
        4: horario.horario_en_horario_v,
    }
    return mapa.get(weekday)


def _minutos_dif(hora_actual, hora_ref):
    """Minutos entre hora_actual y hora_ref (positivo si es más tarde)."""
    hoy = datetime.today()
    dt_a = datetime.combine(hoy, hora_actual)
    dt_r = datetime.combine(hoy, hora_ref)
    return (dt_a - dt_r).total_seconds() / 60


def _clasificar_entrada(alumno, hora_actual):
    """
    Devuelve 'Permitido', 'Retardo' o 'Denegado' para una ENTRADA.
    """
    horario = getattr(alumno, 'alumno_horario', None) or alumno.horario_calculado
    if not horario:
        return 'Denegado'

    hoy = timezone.localdate()
    hora_entrada = _hora_entrada_del_dia(horario, hoy.weekday())
    if not hora_entrada:
        return 'Denegado'

    diff = _minutos_dif(hora_actual, hora_entrada)
    tolerancia = horario.horario_tolerancia or 0
    retardo = horario.horario_retardo or 0

    if diff <= tolerancia:
        return 'Permitido'
    if diff <= tolerancia + retardo:
        return 'Retardo'
    return 'Denegado'   # llegó después del tiempo de retardo


def _respuesta_base(acceso, movimiento, alumno, codigo):
    """Estructura estándar que consume el frontend."""
    if alumno:
        nombre = f"{alumno.alumno_nombre} {alumno.alumno_a_paterno}".strip()
    else:
        nombre = 'Código no registrado'

    if acceso == 'Denegado':
        mensaje = [
            f"Acceso {acceso}",
            f"{movimiento} denegada",
            f"{nombre} - {codigo}",
        ]
    else:
        mensaje = [
            f"Acceso {acceso}",
            f"{movimiento} registrada exitosamente",
            f"{nombre} - {codigo}",
        ]

    return {
        'acceso': acceso,
        'movimiento': movimiento,
        'alumno_id': alumno.alumno_id if alumno else None,
        'alumno_nombre': nombre,
        'alumno_foto': (
            alumno.alumno_foto.url
            if alumno and alumno.alumno_foto else None
        ),
        'codigo': codigo,
        'mensaje': mensaje,   # lista de 3 strings
    }


# ─────────────────────────────────────────────────────────────
# Función principal
# ─────────────────────────────────────────────────────────────
@transaction.atomic
def procesar_lectura_nfc(codigo, canal='nfc'):
    """
    Recibe el código leído por el lector NFC y:
      1) Valida la credencial.
      2) Determina entrada o salida.
      3) Clasifica el acceso (Permitido/Retardo/Denegado).
      4) Guarda el Registro.
      5) Genera Notificación (si el acceso fue Permitido o Retardo).
      6) Devuelve dict con la info para el popup.

    :param codigo: string con el código leído (ej. "20252DSM022")
    :param canal: 'nfc', 'manual', 'qr' (solo informativo)
    """
    codigo = (codigo or '').strip()
    hoy = timezone.localdate()
    ahora = timezone.localtime().time()

    # ── 1) Validar credencial ──
    try:
        credencial = Credenciales.objects.get(creden_codigo=codigo)
    except Credenciales.DoesNotExist:
        # Código inexistente → Denegado
        registro = Registros.objects.create(
            registro_alumno=None,
            registro_codigo=codigo,
            registro_telefono=None,
            registro_fecha=hoy,
            registro_hora_entrada=ahora,
            registro_acceso=Registros.ACCESO_DENEGADO,
        )
        return _respuesta_base('Denegado', 'Entrada', None, codigo)

    if not credencial.creden_activo:
        registro = Registros.objects.create(
            registro_alumno=None,
            registro_codigo=codigo,
            registro_telefono=None,
            registro_fecha=hoy,
            registro_hora_entrada=ahora,
            registro_acceso=Registros.ACCESO_DENEGADO,
        )
        return _respuesta_base('Denegado', 'Entrada', None, codigo)

    # ── 2) Buscar alumno ──
    alumno = Alumnos.objects.filter(alumno_credencial=credencial).first()
    if not alumno:
        Registros.objects.create(
            registro_alumno=None,
            registro_codigo=codigo,
            registro_telefono=None,
            registro_fecha=hoy,
            registro_hora_entrada=ahora,
            registro_acceso=Registros.ACCESO_DENEGADO,
        )
        return _respuesta_base('Denegado', 'Entrada', None, codigo)

    if (alumno.alumno_estado or '').lower() != 'activo':
        Registros.objects.create(
            registro_alumno=alumno,
            registro_codigo=codigo,
            registro_telefono=alumno.alumno_telefono,
            registro_fecha=hoy,
            registro_hora_entrada=ahora,
            registro_acceso=Registros.ACCESO_DENEGADO,
        )
        return _respuesta_base('Denegado', 'Entrada', alumno, codigo)

    # ── 3) ¿Entrada o salida? ──
    ultimo = (
        Registros.objects
        .filter(registro_alumno=alumno, registro_fecha=hoy)
        .order_by('-registro_id')
        .first()
    )
    es_entrada = (ultimo is None) or (ultimo.registro_hora_salida is not None)

    if es_entrada:
        acceso = _clasificar_entrada(alumno, ahora)
        registro = Registros.objects.create(
            registro_alumno=alumno,
            registro_codigo=codigo,
            registro_telefono=alumno.alumno_telefono,
            registro_fecha=hoy,
            registro_hora_entrada=ahora,
            registro_acceso=acceso,
        )
        movimiento = 'Entrada'
    else:
        # La salida siempre se permite (no se evalúa horario de salida)
        ultimo.registro_hora_salida = ahora
        # La salida no cambia el acceso (ya se evaluó al entrar)
        ultimo.save(update_fields=['registro_hora_salida'])
        registro = ultimo
        acceso = ultimo.registro_acceso
        movimiento = 'Salida'

    # ── 4) Notificación al tutor ──
    if acceso in (Registros.ACCESO_PERMITIDO, Registros.ACCESO_RETARDO) and alumno.alumno_telefono:
        texto = (
            f"🏫 *Registro de acceso*\n\n"
            f"👤 {alumno.alumno_nombre} {alumno.alumno_a_paterno}\n"
            f"📅 {ahora.strftime('%d/%m/%Y')} — {ahora.strftime('%H:%M')}\n"
            f"🚪 {movimiento}: *{acceso}*\n\n"
            f"_Mensaje automático del sistema escolar._"
        )
        notif = Notificaciones.objects.create(
            notificacion_registro=registro,
            notificacion_alumno=alumno,
            notificacion_telefono=alumno.alumno_telefono,
            notificacion_mensaje=texto,
            notificacion_estado='Pendiente',
        )
        # Enviar en el momento (con manejo de error para no romper el registro)
        try:
            from acceso.services.notificaciones import enviar_notificacion
            enviar_notificacion(notif.notificacion_id)
        except Exception as e:
            logger.exception(f'No se pudo enviar WhatsApp: {e}')

    return _respuesta_base(acceso, movimiento, alumno, codigo)