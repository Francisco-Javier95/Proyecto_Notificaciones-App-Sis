from django.db import models
from django.utils import timezone


class Tipossangre(models.Model):
    tipo_sangre_id = models.BigAutoField(primary_key=True)
    tipo_sangre_nombre = models.CharField(unique=True, max_length=4)

    class Meta:
        managed = False
        db_table = 'tipossangre'


class Alumnos(models.Model):
    alumno_id = models.BigAutoField(primary_key=True)
    alumno_nombre = models.CharField(max_length=50, verbose_name='Nombre/s', default='')
    alumno_a_paterno = models.CharField(max_length=25, verbose_name='Apellido paterno', default='')
    alumno_a_materno = models.CharField(max_length=25, verbose_name='Apellido materno', default='')
    alumno_foto = models.ImageField(upload_to='imagenes/', blank=True, null=True, default='')
    alumno_matricula = models.CharField(unique=True, max_length=12, verbose_name='Matrícula', default='')
    alumno_carrera = models.ForeignKey('Carreras', models.DO_NOTHING, db_column='alumno_carrera')

    # ─── Campos nuevos ───
    alumno_grupo = models.CharField(
        max_length=1, null=True, blank=True, verbose_name='Grupo',
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')],
        default='A',
    )
    alumno_periodo = models.IntegerField(verbose_name='Periodo', default=1)
    alumno_fecha_inscripcion = models.DateField(
        verbose_name='Fecha de inscripción', null=True, blank=True
    )
    # ─────────────────────

    alumno_curp = models.CharField(unique=True, max_length=20, verbose_name='CURP', default='')
    alumno_no_social = models.CharField(unique=True, max_length=20, verbose_name='Núm. Seguridad Social', default='')
    alumno_alergia = models.CharField(max_length=100, verbose_name='Alergía', default='Nínguna', blank=True, null=True)
    alumno_tipo_sangre = models.ForeignKey(
        Tipossangre, on_delete=models.SET_NULL, db_column='alumno_tipo_sangre',
        blank=True, null=True, verbose_name='Tipo de sangre',
    )
    alumno_telefono = models.CharField(max_length=15, verbose_name='Teléfono', default='')
    alumno_correo = models.CharField(unique=True, max_length=100, verbose_name='Correo electrónico', default='')
    alumno_credencial = models.ForeignKey(
        'Credenciales', models.SET_NULL, db_column='alumno_credencial',
        blank=True, null=True,
    )
    alumno_usuario = models.ForeignKey(
        'Usuarios', models.SET_NULL, db_column='alumno_usuario',
        blank=True, null=True,
    )
    alumno_horario = models.ForeignKey(
        'Horarios', models.SET_NULL, db_column='alumno_horario',
        blank=True, null=True,
    )
    alumno_estado = models.CharField(max_length=15, null=True, verbose_name='Estado', default='Activo')

    def save(self, *args, **kwargs):
        """
        Auto-asigna el horario según (carrera, grupo, periodo) si no se
        especificó uno manualmente.
        """
        if not self.alumno_horario_id and self.alumno_carrera_id:
            horario = Horarios.objects.filter(
                horario_carrera_id=self.alumno_carrera_id,
                horario_grupo=self.alumno_grupo,
                horario_periodo=self.alumno_periodo,
            ).first()
            if horario:
                self.alumno_horario = horario
        super().save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        if self.alumno_foto:
            self.alumno_foto.storage.delete(self.alumno_foto.name)
        super().delete(using=using, keep_parents=keep_parents)

    class Meta:
        managed = False
        db_table = 'alumnos'


class Carreras(models.Model):
    carrera_id = models.BigAutoField(primary_key=True)
    carrera_nombre = models.CharField(unique=True, max_length=50)
    carrera_periodo = models.CharField(max_length=15)  # Bimestral, Trimestral, Cuatrimestral, Semestral
    carrera_duracion_anios = models.IntegerField(default=3)
    carrera_numero_grupos = models.IntegerField(default=1)

    class Meta:
        managed = False
        db_table = 'carreras'

    def __str__(self):
        return self.carrera_nombre


class Credenciales(models.Model):
    creden_id = models.BigAutoField(primary_key=True)
    creden_codigo = models.CharField(unique=True, max_length=30)
    creden_contrasenia = models.CharField(max_length=100)
    creden_activo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'credenciales'


class Horarios(models.Model):
    horario_id = models.BigAutoField(primary_key=True)
    horario_carrera = models.ForeignKey(Carreras, models.DO_NOTHING, db_column='horario_carrera')
    horario_nombre = models.CharField(
        max_length=50, verbose_name='Nombre del horario',
        help_text='Ej. "1° A Matutino"',
    )
    horario_grupo = models.CharField(max_length=1, verbose_name='Grupo', default='A',
                                     choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    horario_periodo = models.IntegerField(verbose_name='Periodo', default=1)

    horario_en_horario_l = models.TimeField(blank=True, null=True)
    horario_sa_horario_l = models.TimeField(blank=True, null=True)
    horario_en_horario_m = models.TimeField(blank=True, null=True)
    horario_sa_horario_m = models.TimeField(blank=True, null=True)
    horario_en_horario_mi = models.TimeField(blank=True, null=True)
    horario_sa_horario_mi = models.TimeField(blank=True, null=True)
    horario_en_horario_j = models.TimeField(blank=True, null=True)
    horario_sa_horario_j = models.TimeField(blank=True, null=True)
    horario_en_horario_v = models.TimeField(blank=True, null=True)
    horario_sa_horario_v = models.TimeField(blank=True, null=True)
    horario_tolerancia = models.IntegerField(default=15)
    horario_retardo = models.IntegerField(default=5)

    BLOQUES_HORAS = [
        (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13),
        (13, 14), (14, 15), (15, 16), (16, 17), (17, 18), (18, 19),
    ]

    CAMPOS_DIAS = {
        'Lunes':     ('horario_en_horario_l',  'horario_sa_horario_l'),
        'Martes':    ('horario_en_horario_m',  'horario_sa_horario_m'),
        'Miércoles': ('horario_en_horario_mi', 'horario_sa_horario_mi'),
        'Jueves':    ('horario_en_horario_j',  'horario_sa_horario_j'),
        'Viernes':   ('horario_en_horario_v',  'horario_sa_horario_v'),
    }

    def bloques_por_dia(self):
        resultado = {dia: {} for dia in self.CAMPOS_DIAS}
        for dia, (campo_en, campo_sa) in self.CAMPOS_DIAS.items():
            h_en = getattr(self, campo_en)
            h_sa = getattr(self, campo_sa)
            for (h_ini, h_fin) in self.BLOQUES_HORAS:
                etiqueta = f'{h_ini}:00 - {h_fin}:00'
                marcado = False
                if h_en and h_sa and h_en < h_sa:
                    marcado = (h_en.hour < h_fin) and (h_sa.hour > h_ini)
                resultado[dia][etiqueta] = marcado
        return resultado

    def __str__(self):
        return f"{self.horario_nombre} — {self.horario_grupo} ({self.horario_periodo})"

    class Meta:
        managed = False
        db_table = 'horarios'
        # ⚠️ CLAVE: incluir grupo en la unicidad
        unique_together = (('horario_carrera', 'horario_grupo', 'horario_periodo'),)


class Notificaciones(models.Model):
    notificacion_id = models.BigAutoField(primary_key=True, db_column='notificacion_id')
    notificacion_registro = models.ForeignKey('Registros', models.CASCADE, db_column='notificacion_registro')
    notificacion_alumno = models.ForeignKey(Alumnos, models.CASCADE, db_column='notificacion_alumno')
    notificacion_telefono = models.CharField(max_length=15, db_column='notificacion_telefono')
    notificacion_mensaje = models.TextField(db_column='notificacion_mensaje')
    notificacion_fecha_envio = models.DateTimeField(blank=True, null=True, db_column='notificacion_fecha_envio')
    notificacion_estado = models.CharField(max_length=15, db_column='notificacion_estado', default='Pendiente')

    class Meta:
        managed = False
        db_table = 'notificaciones'


class Registros(models.Model):
    ACCESO_PERMITIDO = 'Permitido'
    ACCESO_RETARDO = 'Retardo'
    ACCESO_DENEGADO = 'Denegado'
    ACCESO_CHOICES = [
        (ACCESO_PERMITIDO, 'Permitido'),
        (ACCESO_RETARDO, 'Retardo'),
        (ACCESO_DENEGADO, 'Denegado'),
    ]

    registro_id = models.BigAutoField(primary_key=True)
    registro_alumno = models.ForeignKey(
        Alumnos, models.SET_NULL, db_column='registro_alumno',
        blank=True, null=True, related_name='registros',
    )
    registro_codigo = models.CharField(max_length=30, verbose_name='Código NFC')
    registro_telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name='Teléfono del tutor')
    registro_fecha = models.DateField(default=timezone.now)
    registro_hora_entrada = models.TimeField(blank=True, null=True)
    registro_hora_salida = models.TimeField(blank=True, null=True)
    registro_acceso = models.CharField(max_length=15, choices=ACCESO_CHOICES, default=ACCESO_DENEGADO)

    class Meta:
        managed = False
        db_table = 'registros'
        ordering = ['-registro_fecha', '-registro_id']

    @property
    def tipo_movimiento(self):
        """Devuelve 'Entrada' o 'Salida' según el estado del registro."""
        return 'Entrada' if self.registro_hora_entrada and not self.registro_hora_salida else 'Salida'

    @property
    def nombre_alumno(self):
        if self.registro_alumno:
            a = self.registro_alumno
            return f"{a.alumno_nombre} {a.alumno_a_paterno} {a.alumno_a_materno}".strip()
        return 'Código no registrado'

    @property
    def foto_alumno(self):
        if self.registro_alumno and self.registro_alumno.alumno_foto:
            return self.registro_alumno.alumno_foto.url
        return None

class Privilegios(models.Model):
    privilegio_id = models.BigAutoField(primary_key=True)
    privilegio_nombre = models.CharField(unique=True, max_length=30)
    privilegio_descripcion = models.CharField(max_length=100, blank=True, null=True)
    privilegio_nivel = models.IntegerField(unique=True)

    class Meta:
        managed = False
        db_table = 'privilegios'


class Usuarios(models.Model):
    usuario_id = models.BigAutoField(primary_key=True)
    usuario_nombre = models.CharField(max_length=50)
    usuario_a_paterno = models.CharField(max_length=25)
    usuario_a_materno = models.CharField(max_length=25)
    usuario_correo = models.CharField(unique=True, max_length=100)
    usuario_contrasenia = models.CharField(max_length=255)
    usuario_privilegio = models.ForeignKey(Privilegios, models.DO_NOTHING, db_column='usuario_privilegio')
    usuario_activo = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'usuarios'

@property
def horario_calculado(self):
    from acceso.services.horario_alumno import calcular_horario_alumno
    return calcular_horario_alumno(self)