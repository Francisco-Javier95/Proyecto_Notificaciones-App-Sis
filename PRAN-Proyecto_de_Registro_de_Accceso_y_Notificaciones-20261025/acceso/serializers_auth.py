import re
from django.core.exceptions import ValidationError
from django.core.validators import validate_email


RE_CURP = re.compile(r'^[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d$')
RE_MATRICULA = re.compile(r'^[A-Z0-9]{6,12}$')


def validar_email(valor):
    if not valor:
        raise ValidationError('El correo electrónico es obligatorio.')
    try:
        validate_email(valor)
    except ValidationError:
        raise ValidationError('El correo electrónico no tiene un formato válido.')
    return valor.strip().lower()


def validar_password(valor):
    if not valor:
        raise ValidationError('La contraseña es obligatoria.')
    if len(valor) < 8:
        raise ValidationError('La contraseña debe tener al menos 8 caracteres.')
    return valor


def validar_curp(valor):
    if not valor:
        raise ValidationError('La CURP es obligatoria.')
    valor = valor.strip().upper()
    if not RE_CURP.match(valor):
        raise ValidationError('La CURP no tiene un formato válido (18 caracteres).')
    return valor


def validar_matricula(valor):
    if not valor:
        raise ValidationError('La matrícula es obligatoria.')
    valor = valor.strip().upper()
    if not RE_MATRICULA.match(valor):
        raise ValidationError('La matrícula no tiene un formato válido.')
    return valor


def validar_login_payload(data):
    """Valida el body de /api/auth/login/."""
    errores = {}
    try:
        correo = validar_email(data.get('correo'))
    except ValidationError as e:
        errores['correo'] = e.messages[0]
    try:
        password = validar_password(data.get('password'))
    except ValidationError as e:
        errores['password'] = e.messages[0]

    if errores:
        raise ValidationError(errores)

    return {'correo': correo, 'password': password}


def validar_reset_payload(data):
    """Valida el body de /api/auth/reset-password/.

    Acepta tanto los nombres de clave antiguos ('password', 'password2')
    como los nuevos ('nueva_password', 'confirmar_password') para
    mantener compatibilidad con distintos clientes (Flutter, curl, etc.).
    """
    errores = {}

    # Inicializamos las variables ANTES del try para evitar UnboundLocalError
    correo = None
    curp = None
    matricula = None
    password = None
    password2 = None

    try:
        correo = validar_email(data.get('correo'))
    except ValidationError as e:
        errores['correo'] = e.messages[0]

    try:
        curp = validar_curp(data.get('curp'))
    except ValidationError as e:
        errores['curp'] = e.messages[0]

    try:
        matricula = validar_matricula(data.get('matricula'))
    except ValidationError as e:
        errores['matricula'] = e.messages[0]

    # Aceptamos ambos nombres de clave (compatibilidad Flutter / curl)
    raw_password = data.get('password') or data.get('nueva_password')
    raw_password2 = data.get('password2') or data.get('confirmar_password')

    try:
        password = validar_password(raw_password)
    except ValidationError as e:
        errores['password'] = e.messages[0]

    # password2 siempre se puede asignar (aunque sea '')
    password2 = raw_password2 or ''

    # Solo comparamos si password es válida; si no, ya hay error de password
    if password is not None and password != password2:
        errores['password2'] = 'Las contraseñas no coinciden.'

    if errores:
        raise ValidationError(errores)

    return {
        'correo': correo,
        'curp': curp,
        'matricula': matricula,
        'password': password,
    }