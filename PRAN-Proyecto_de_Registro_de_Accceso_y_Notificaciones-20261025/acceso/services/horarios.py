from datetime import time
from acceso.models import Horarios, Carreras


PERIODOS_POR_ANIO = {
    'Bimestral': 6,
    'Trimestral': 4,
    'Cuatrimestral': 3,
    'Semestral': 2,
}

LETRAS_GRUPO = ['A', 'B', 'C', 'D']

# Horas por defecto al crear cada horario
HORA_ENTRADA_DEF = time(9, 0)
HORA_SALIDA_DEF = time(15, 0)


def calcular_total_horarios(periodo, duracion_anios, numero_grupos):
    por_anio = PERIODOS_POR_ANIO.get(periodo, 0)
    return por_anio * duracion_anios * numero_grupos


def generar_horarios_para_carrera(carrera):
    """
    Crea los horarios faltantes para una carrera.
    Es idempotente: si ya existen (misma carrera + mismo horario_periodo),
    no los duplica. Al crear, pone 9:00 de entrada y 15:00 de salida
    de lunes a viernes.
    """
    por_anio = PERIODOS_POR_ANIO.get(carrera.carrera_periodo, 0)
    if por_anio == 0:
        raise ValueError(f'Periodo desconocido: {carrera.carrera_periodo}')

    total_periodos = por_anio * carrera.carrera_duracion_anios
    letras = LETRAS_GRUPO[: carrera.carrera_numero_grupos]

    existentes = set(
        Horarios.objects
        .filter(horario_carrera=carrera)
        .values_list('horario_periodo', flat=True)
    )

    creados = []
    for num_periodo in range(1, total_periodos + 1):
        for letra in letras:
            nombre_periodo = f'{num_periodo}{letra}'  # ej. "1A", "9D"

            if nombre_periodo in existentes:
                continue

            Horarios.objects.create(
                horario_carrera=carrera,
                horario_periodo=nombre_periodo,
                horario_tolerancia=15,
                horario_retardo=5,
                horario_en_horario_l=HORA_ENTRADA_DEF,
                horario_sa_horario_l=HORA_SALIDA_DEF,
                horario_en_horario_m=HORA_ENTRADA_DEF,
                horario_sa_horario_m=HORA_SALIDA_DEF,
                horario_en_horario_mi=HORA_ENTRADA_DEF,
                horario_sa_horario_mi=HORA_SALIDA_DEF,
                horario_en_horario_j=HORA_ENTRADA_DEF,
                horario_sa_horario_j=HORA_SALIDA_DEF,
                horario_en_horario_v=HORA_ENTRADA_DEF,
                horario_sa_horario_v=HORA_SALIDA_DEF,
            )
            creados.append(nombre_periodo)

    return creados