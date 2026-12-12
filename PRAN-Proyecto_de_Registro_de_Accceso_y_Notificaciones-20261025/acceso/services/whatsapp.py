"""
Servicio de envío de notificaciones por WhatsApp Cloud API (Meta).

Documentación: https://developers.facebook.com/docs/whatsapp/cloud-api
"""
import logging
import re
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _normalizar_telefono(telefono):
    """
    Normaliza un número de teléfono al formato internacional sin '+' ni espacios.
    Ejemplo: '2471242745' → '5212471242745' (México con lada 52 y '1' móvil)
    Ajusta la lada según tu país.
    """
    if not telefono:
        return None
    solo_digitos = re.sub(r'\D', '', str(telefono))

    # Si ya viene con lada de país (52 para México), respetarla
    if solo_digitos.startswith('52') and len(solo_digitos) >= 12:
        # Aseguramos el '1' de móvil si falta
        if not solo_digitos.startswith('521'):
            solo_digitos = '521' + solo_digitos[2:]
        return solo_digitos

    # Número local de 10 dígitos (México) → agregar 521
    if len(solo_digitos) == 10:
        return '521' + solo_digitos

    # Fallback: devolver tal cual
    return solo_digitos


def enviar_whatsapp(telefono, mensaje):
    """
    Envía un mensaje de texto plano por WhatsApp Cloud API.

    :return: (ok: bool, detalle: str)
    """
    if settings.NOTIFICACIONES_MODO == 'simulado':
        logger.info(f"[SIMULADO WHATSAPP] → {telefono}: {mensaje}")
        return True, 'simulado'

    if not settings.WHATSAPP_ACTIVO:
        logger.warning('WhatsApp no está activo. Configura WHATSAPP_TOKEN y WHATSAPP_PHONE_ID.')
        return False, 'whatsapp_inactivo'

    telefono_norm = _normalizar_telefono(telefono)
    if not telefono_norm:
        return False, 'telefono_invalido'

    url = (
        f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/"
        f"{settings.WHATSAPP_PHONE_ID}/messages"
    )
    headers = {
        'Authorization': f'Bearer {settings.WHATSAPP_TOKEN}',
        'Content-Type': 'application/json',
    }
    payload = {
        'messaging_product': 'whatsapp',
        'to': telefono_norm,
        'type': 'text',
        'text': {'body': mensaje[:4096]},   # límite de WhatsApp
    }

    try:
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        if r.status_code in (200, 201):
            data = r.json()
            msg_id = data.get('messages', [{}])[0].get('id', '?')
            logger.info(f"WhatsApp enviado a {telefono_norm} (id={msg_id})")
            return True, msg_id
        else:
            logger.error(f"WhatsApp error {r.status_code}: {r.text}")
            return False, f"http_{r.status_code}"
    except requests.Timeout:
        logger.error('WhatsApp timeout')
        return False, 'timeout'
    except Exception as e:
        logger.exception(f'Error WhatsApp: {e}')
        return False, str(e)