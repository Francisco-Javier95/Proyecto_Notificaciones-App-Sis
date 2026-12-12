import logging
from django.utils import timezone
from acceso.models import Notificaciones
from acceso.services.whatsapp import enviar_whatsapp

logger = logging.getLogger(__name__)


def enviar_notificacion(notificacion_id):
    """
    Envía una notificación pendiente por WhatsApp.
    Devuelve True si se envió, False si falló.
    """
    try:
        notif = Notificaciones.objects.select_related(
            'notificacion_alumno'
        ).get(notificacion_id=notificacion_id)
    except Notificaciones.DoesNotExist:
        logger.warning(f'Notificación {notificacion_id} no existe.')
        return False

    if notif.notificacion_estado != 'Pendiente':
        logger.info(
            f'Notificación {notificacion_id} ya está en estado '
            f'{notif.notificacion_estado}.'
        )
        return False

    ok, detalle = enviar_whatsapp(
        notif.notificacion_telefono,
        notif.notificacion_mensaje,
    )

    if ok:
        notif.notificacion_estado = 'Enviada'
        notif.notificacion_fecha_envio = timezone.now()
    else:
        notif.notificacion_estado = 'Error'

    notif.save(update_fields=[
        'notificacion_estado', 'notificacion_fecha_envio'
    ])
    return ok


def enviar_pendientes(limite=50):
    """
    Envía todas las notificaciones pendientes.
    Útil para llamar desde un comando o tarea programada.
    """
    pendientes = (
        Notificaciones.objects
        .filter(notificacion_estado='Pendiente')
        .order_by('notificacion_id')[:limite]
    )
    enviadas = 0
    for n in pendientes:
        if enviar_notificacion(n.notificacion_id):
            enviadas += 1
    return enviadas