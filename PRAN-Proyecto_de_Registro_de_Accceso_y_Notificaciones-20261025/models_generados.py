# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Alumnos(models.Model):
    alumno_id = models.BigAutoField(primary_key=True)
    alumno_nombre = models.CharField(max_length=50)
    alumno_a_paterno = models.CharField(max_length=25)
    alumno_a_materno = models.CharField(max_length=25)
    alumno_foto = models.CharField(max_length=255, blank=True, null=True)
    alumno_matricula = models.CharField(unique=True, max_length=12)
    alumno_carrera = models.ForeignKey('Carreras', models.DO_NOTHING, db_column='alumno_carrera')
    alumno_curp = models.CharField(unique=True, max_length=20)
    alumno_no_social = models.CharField(unique=True, max_length=20)
    alumno_alergia = models.CharField(max_length=100, blank=True, null=True)
    alumno_tipo_sangre = models.ForeignKey('Tipossangre', models.DB_SET_NULL, db_column='alumno_tipo_sangre', blank=True, null=True)
    alumno_telefono = models.CharField(max_length=15)
    alumno_correo = models.CharField(unique=True, max_length=100)
    alumno_credencial = models.ForeignKey('Credenciales', models.DB_SET_NULL, db_column='alumno_credencial', blank=True, null=True)
    alumno_usuario = models.ForeignKey('Usuarios', models.DB_SET_NULL, db_column='alumno_usuario', blank=True, null=True)
    alumno_horario = models.ForeignKey('Horarios', models.DO_NOTHING, db_column='alumno_horario', blank=True, null=True)
    alumno_estado = models.CharField(max_length=15)

    class Meta:
        managed = False
        db_table = 'alumnos'


class Carreras(models.Model):
    carrera_id = models.BigAutoField(primary_key=True)
    carrera_nombre = models.CharField(unique=True, max_length=50)
    carrera_periodo = models.CharField(max_length=15)

    class Meta:
        managed = False
        db_table = 'carreras'


class Credenciales(models.Model):
    creden_id = models.BigAutoField(primary_key=True)
    creden_codigo = models.CharField(unique=True, max_length=30)
    creden_contrasenia = models.CharField(max_length=100)
    creden_activo = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'credenciales'


class Estadosalumno(models.Model):
    estado_id = models.BigAutoField(primary_key=True)
    estado_nombre = models.CharField(unique=True, max_length=15)
    estado_color = models.CharField(max_length=7, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'estadosalumno'


class Horarios(models.Model):
    horario_id = models.BigAutoField(primary_key=True)
    horario_carrera = models.ForeignKey(Carreras, models.DO_NOTHING, db_column='horario_carrera')
    horario_periodo = models.CharField(max_length=50)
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
    horario_tolerancia = models.JSONField()
    horario_retardo = models.JSONField()

    class Meta:
        managed = False
        db_table = 'horarios'
        unique_together = (('horario_carrera', 'horario_periodo'),)


class Notificaciones(models.Model):
    notificacion_id = models.BigAutoField(primary_key=True)
    notificacion_registro = models.ForeignKey('Registros', models.DB_CASCADE, db_column='notificacion_registro')
    notificacion_alumno = models.ForeignKey(Alumnos, models.DB_CASCADE, db_column='notificacion_alumno')
    notificacion_telefono = models.CharField(max_length=15)
    notificacion_mensaje = models.TextField()
    notificacion_fecha_envio = models.DateTimeField(blank=True, null=True)
    notificacion_estado = models.CharField(max_length=15)

    class Meta:
        managed = False
        db_table = 'notificaciones'


class Privilegios(models.Model):
    privilegio_id = models.BigAutoField(primary_key=True)
    privilegio_nombre = models.CharField(unique=True, max_length=30)
    privilegio_descripcion = models.CharField(max_length=100, blank=True, null=True)
    privilegio_nivel = models.IntegerField(unique=True)

    class Meta:
        managed = False
        db_table = 'privilegios'


class Registros(models.Model):
    registro_id = models.BigAutoField(primary_key=True)
    registro_alumno = models.ForeignKey(Alumnos, models.DB_CASCADE, db_column='registro_alumno')
    registro_fecha = models.DateField()
    registro_hora_entrada = models.TimeField(blank=True, null=True)
    registro_hora_salida = models.TimeField(blank=True, null=True)
    registro_accion = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'registros'


class Tipossangre(models.Model):
    tipo_sangre_id = models.BigAutoField(primary_key=True)
    tipo_sangre_nombre = models.CharField(unique=True, max_length=4)

    class Meta:
        managed = False
        db_table = 'tipossangre'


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
