from datetime import date
from acceso.models import Horarios

PERIODOS_POR_ANIO = {
    'Bimestral': 6,
    'Trimestral': 4,
    'Cuatrimestral': 3,
    'Semestral': 2,
}


def calcular_numero_periodo(fecha_ingreso, periodo_tipo, fecha_actual=None):
    if fecha_ingreso is None:
        return 1

    fecha_actual = fecha_actual or date.today()
    por_anio = PERIODOS_POR_ANIO.get(periodo_tipo)
    if not por_anio:
        return 1

    # Meses por período (aprox.)
    meses_por_periodo = 12 / por_anio

    # Diferencia en meses
    meses = (fecha_actual.year - fecha_ingreso.year) * 12 + \
            (fecha_actual.month - fecha_ingreso.month)
    if fecha_actual.day < fecha_ingreso.day:
        meses -= 1

    if meses < 0:
        return 1

    numero = int(meses // meses_por_periodo) + 1
    return max(1, numero)


def calcular_horario_alumno(alumno, fecha_actual=None):
    from acceso.models import Horarios

    if not alumno or not alumno.alumno_carrera_id:
        return None

    qs = Horarios.objects.filter(
        horario_carrera_id=alumno.alumno_carrera_id,
        horario_grupo=alumno.alumno_grupo,
        horario_periodo=alumno.alumno_periodo,
    )

    return qs.first()


def actualizar_horario_alumno(alumno, fecha_actual=None):
    horario = calcular_horario_alumno(alumno, fecha_actual=fecha_actual)
    if horario is not None and alumno.alumno_horario_id != horario.horario_id:
        alumno.alumno_horario = horario
        alumno.save(update_fields=['alumno_horario'])
    return horario