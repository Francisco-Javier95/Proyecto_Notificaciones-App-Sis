from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from .models import Alumnos


@csrf_exempt
@require_GET
def credencial_alumno(request, alumno_id):
    """
    GET /api/alumnos/<alumno_id>/credencial/

    Devuelve todos los datos necesarios para pintar la credencial del alumno.
    No incluye el hash de contraseña ni datos de login.
    """
    alumno = (
        Alumnos.objects
        .select_related('alumno_carrera', 'alumno_tipo_sangre', 'alumno_credencial')
        .filter(alumno_id=alumno_id)
        .first()
    )

    if alumno is None:
        return JsonResponse(
            {'ok': False, 'error': 'Alumno no encontrado.'},
            status=404,
        )

    cred = alumno.alumno_credencial

    return JsonResponse({
        'ok': True,
        'credencial': {
            'alumno_id': alumno.alumno_id,
            'nombre_completo': (
                f"{alumno.alumno_nombre} "
                f"{alumno.alumno_a_paterno} "
                f"{alumno.alumno_a_materno}"
            ).strip(),
            'matricula': alumno.alumno_matricula,
            'curp': alumno.alumno_curp,
            'no_social': alumno.alumno_no_social,
            'alergia': alumno.alumno_alergia or 'Ninguna',
            'tipo_sangre': (
                alumno.alumno_tipo_sangre.tipo_sangre_nombre
                if alumno.alumno_tipo_sangre else None
            ),
            'telefono_tutor': alumno.alumno_telefono,
            'foto': alumno.alumno_foto.url if alumno.alumno_foto else None,
            'carrera': (
                alumno.alumno_carrera.carrera_nombre
                if alumno.alumno_carrera else None
            ),
            'grupo': alumno.alumno_grupo,
            'periodo': alumno.alumno_periodo,
            # Estado de la credencial (no del alumno)
            'creden_activo': bool(cred.creden_activo) if cred else False,
            'creden_codigo': cred.creden_codigo if cred else None,
            'institucion': 'Universidad Tecnológica de Tlaxcala',
        },
    })