from django import forms
# Widget que permite validar los archivos que permitira el campo de imagen
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
# Importar el widget que tiene ambos campos no deseados del fomulario en el campo de imagen
from django.forms.widgets import ClearableFileInput
from PIL import Image
from django.contrib.auth.hashers import make_password

from acceso.models import Alumnos, Carreras, Horarios, Tipossangre, Usuarios, Privilegios


# Widget personalizado del campo imagen para que no se muestren
# - Currently: <nombre_archivo> (el enlace)
# - Clear (el checkbox)

class ImagenSinClearWidget(ClearableFileInput):
    template_name = 'acceso/widgets/imagen_sin_clear.html'

    # Este metodo filtra los archivos en el navegador
    def __init__(self, attrs = None):
        default_attrs = {'accept': 'image/*'}
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)

class PasswordConOjo(forms.PasswordInput):
    template_name = 'acceso/widgets/password_con_ojo.html'

    def __init__(self, attrs = None):
        default_attrs = {'class': 'form-control'}
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)

class AlumnoForm(forms.ModelForm):
    alumno_estado = forms.ChoiceField(
        choices=[('Activo', 'Activo'), ('Suspendido', 'Suspendido'), ('Baja', 'Baja')],
        required=True, label='Estado', initial='Activo',
    )

    class Meta:
        model = Alumnos
        exclude = [
            'alumno_credencial',
            'alumno_usuario',
            'alumno_horario',   # ← auto-asignado por el modelo
        ]
        widgets = {
            'alumno_foto': ImagenSinClearWidget(attrs={'accept': 'image/*'}),
            'alumno_fecha_inscripcion': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['alumno_foto'].validators.append(
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png'],
                message='Solo se permiten imágenes en formato JPG o PNG.',
            )
        )

        self.fields['alumno_carrera'].queryset = Carreras.objects.all().order_by('carrera_id')
        # Poblar tipos de sangre 
        self.fields['alumno_tipo_sangre'].choices = [
            (t.tipo_sangre_id, t.tipo_sangre_nombre)
            for t in Tipossangre.objects.all().order_by('tipo_sangre_id')
        ]
        self.fields['alumno_tipo_sangre'].empty_label = '— Selecciona —'

        self.fields['alumno_grupo'].widget.attrs.update({'class': 'form-select'})
        self.fields['alumno_periodo'].widget.attrs.update({
            'class': 'form-control', 'min': 1, 'max': 12,
        })

        placeholders = {
            'alumno_nombre': 'Ej. Francisco Javier',
            'alumno_a_paterno': 'Ej. Sánchez',
            'alumno_a_materno': 'Ej. Islas',
            'alumno_matricula': 'Ej. 20252DSM022',
            'alumno_curp': 'Ej. PELJ060101HDFRRN01',
            'alumno_no_social': 'Ej. 12345678901',
            'alumno_alergia': 'Ej. Penicilina (o "Ninguna")',
            'alumno_telefono': 'Ej. 2471242745',
            'alumno_correo': 'Ej. javsani95@gmail.com',
        }
        for campo, texto in placeholders.items():
            if campo in self.fields:
                self.fields[campo].widget.attrs.update({
                    'placeholder': texto, 'class': 'form-control',
                })

    def clean(self):
        """Valida que exista un horario para (carrera, grupo, periodo)."""
        cleaned = super().clean()
        carrera = cleaned.get('alumno_carrera')
        grupo = cleaned.get('alumno_grupo')
        periodo = cleaned.get('alumno_periodo')

        if carrera and grupo and periodo:
            existe = Horarios.objects.filter(
                horario_carrera=carrera,
                horario_grupo=grupo,
                horario_periodo=periodo,
            ).exists()
            if not existe:
                raise forms.ValidationError(
                    f'No existe un horario registrado para '
                    f'{carrera.carrera_nombre} — Grupo {grupo} — Periodo {periodo}. '
                    f'Registra primero el horario.'
                )
        return cleaned



    def clean_alumno_foto(self):
        foto = self.cleaned_data.get('alumno_foto')

        # Si no se subió archivo nuevo (edición sin cambiar foto), no validar
        if not foto or not hasattr(foto, 'file'):
            return foto

        try:
            img = Image.open(foto.file)
            formato = img.format # 'JPG', 'JPEG', 'PNG', etc.

            if formato not in ['JPEG', 'PNG']:
                raise ValidationError('Solo se permiten imágenes JPG o PNG.')

            # regresar el puntero al inicio (MUY IMPORTANTE)
            foto.file.seek(0)
        except ValidationError:
            raise
        except Exception:
            raise ValidationError('El archivo no es una imagen válida.')

        return foto

class UsuarioForm(forms.ModelForm):
    # ----- Contraseña como input de tipo password -----
    usuario_contrasenia = forms.CharField(
        widget=PasswordConOjo(attrs={'render_value': False}),
        required=False,
        label='Contraseña'
    )

    # Select simple de estado (texto plano)
    usuario_activo = forms.ChoiceField(
        choices = [(1, 'Activo'), (0, 'Inactivo')],
        required = True,
        label = 'Estado',
        initial = 1,
    )

    class Meta:
        model = Usuarios
        # Excluimos FKs automaticos y estado
        exclude = []

    def __init__(self, *args, **kwards):
        super().__init__(*args, **kwards)

        es_edicion_estudiante = (
            self.instance and self.instance.pk and self.instance.usuario_privilegio_id == 4
        )

        if es_edicion_estudiante:
            # Bloquear el campo: se muestra como texto plano en el template
            self.fields['usuario_privilegio'].disabled = True
            self.fields['usuario_privilegio'].choices = [
                (p.privilegio_id, p.privilegio_nombre)
                for p in Privilegios.objects.order_by('privilegio_id')
            ]
        else:
            # Poblar carrera existentes
            self.fields['usuario_privilegio'].choices = [
                (p.privilegio_id, p.privilegio_nombre)
                for p in Privilegios.objects.exclude(
                    privilegio_nivel__in = [1, 4]
                ).order_by('privilegio_id')
            ]

        # Iniciales al editar
        if self.instance and self.instance.pk:
            self.fields['usuario_activo'].initial = self.instance.usuario_activo

        # ----- Placeholder -----
        placeholders = {
            'usuario_nombre': 'Ej. Francisco Javier',
            'usuario_a_paterno': 'Ej. Sánchez',
            'usuario_a_materno': 'Ej. Islas',
            'usuario_correo': 'Ej. javsani95@gmail.com',
            'usuario_contrasenia': 'Ej. ********',
        }
        for campo, texto in placeholders.items():
            if campo in self.fields:
                self.fields[campo].widget.attrs.update({
                    'placeholder': texto,
                    'class': 'form-control'
                })

        if self.instance and self.instance.pk:
            self.fields['usuario_contrasenia'].help_text = (
                'Deja vacío para conservar la contraseña actual.'
            )
        else:
            self.fields['usuario_contrasenia'].help_text = ''

    def clean_usuario_contrasenia(self):
        valor = self.cleaned_data.get('usuario_contrasenia')

        if self.instance and self.instance.pk:
            if not valor:
                return self.instance.usuario_contrasenia
            return make_password(valor)

        if not valor:
            raise forms.ValidationError('La contraseña es obligatoria')

        return make_password(valor)

    def clean(self):
        cleaned = super().clean()
        if (self.instance and self.instance.pk and self.instance.usuario_privilegio_id == 4):
            cleaned['usuario_privilegio'] = self.instance.usuario_privilegio
        return cleaned


class CarreraForm(forms.ModelForm):
    PERIODOS = [
        ('Bimestral', 'Bimestral (6 períodos por año)'),
        ('Trimestral', 'Trimestral (4 períodos por año)'),
        ('Cuatrimestral', 'Cuatrimestral (3 períodos por año)'),
        ('Semestral', 'Semestral (2 períodos por año)'),
    ]
    GRUPOS = [(i, letra) for i, letra in enumerate(['A', 'B', 'C', 'D'], start=1)]

    carrera_periodo = forms.ChoiceField(
        choices=PERIODOS, required=True, label='Periodo'
    )
    carrera_duracion_anios = forms.IntegerField(
        required=True, min_value=1, max_value=6, label='Duración (años)',
        initial=3
    )
    carrera_numero_grupos = forms.ChoiceField(
        choices=GRUPOS, required=True, label='Número de grupos',
        initial=1,
        help_text='Cantidad de grupos: 1=A, 2=A y B, 3=A, B y C, 4=A, B, C y D.'
    )

    class Meta:
        model = Carreras
        fields = ['carrera_nombre', 'carrera_periodo',
                  'carrera_duracion_anios', 'carrera_numero_grupos']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'carrera_nombre': 'Ej. Desarrollo de Software Multiplataforma',
        }
        for campo, texto in placeholders.items():
            self.fields[campo].widget.attrs.update({
                'placeholder': texto, 'class': 'form-control'
            })
        for campo in ['carrera_periodo', 'carrera_duracion_anios', 'carrera_numero_grupos']:
            self.fields[campo].widget.attrs.update({'class': 'form-control'})

    def clean_carrera_nombre(self):
        nombre = self.cleaned_data.get('carrera_nombre')
        qs = Carreras.objects.filter(carrera_nombre=nombre)
        if self.instance and self.instance.pk:
            qs = qs.exclude(carrera_id=self.instance.carrera_id)
        if qs.exists():
            raise forms.ValidationError('Ya existe una carrera con ese nombre.')
        return nombre


class HorarioForm(forms.ModelForm):
    class Meta:
        model = Horarios
        fields = [
            # Identificación del horario
            'horario_carrera',
            'horario_nombre',
            'horario_grupo',
            'horario_periodo',
            # Reglas de tolerancia
            'horario_tolerancia',
            'horario_retardo',
            # Horas por día
            'horario_en_horario_l', 'horario_sa_horario_l',
            'horario_en_horario_m', 'horario_sa_horario_m',
            'horario_en_horario_mi', 'horario_sa_horario_mi',
            'horario_en_horario_j', 'horario_sa_horario_j',
            'horario_en_horario_v', 'horario_sa_horario_v',
        ]
        widgets = {
            'horario_en_horario_l': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_sa_horario_l': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_en_horario_m': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_sa_horario_m': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_en_horario_mi': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_sa_horario_mi': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_en_horario_j': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_sa_horario_j': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_en_horario_v': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'horario_sa_horario_v': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Carrera como queryset (mejor que choices)
        self.fields['horario_carrera'].queryset = Carreras.objects.all().order_by('carrera_id')
        self.fields['horario_carrera'].empty_label = '— Selecciona una carrera —'
        self.fields['horario_carrera'].widget.attrs.update({'class': 'form-select'})

        # Grupo (A, B, C, D)
        self.fields['horario_grupo'].widget.attrs.update({'class': 'form-select'})

        # Texto y números
        self.fields['horario_nombre'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Ej. 1° A Matutino',
        })
        self.fields['horario_periodo'].widget.attrs.update({
            'class': 'form-control',
            'min': 1,
            'max': 12,
        })
        self.fields['horario_tolerancia'].widget.attrs.update({
            'class': 'form-control',
            'min': 0,
            'max': 120,
        })
        self.fields['horario_retardo'].widget.attrs.update({
            'class': 'form-control',
            'min': 0,
            'max': 120,
        })

        # Al editar, ocultar carrera (no se debe cambiar una vez creado)
        if self.instance and self.instance.pk:
            self.fields['horario_carrera'].disabled = True

    def clean(self):
        cleaned = super().clean()
        carrera = cleaned.get('horario_carrera')
        grupo = cleaned.get('horario_grupo')
        periodo = cleaned.get('horario_periodo')

        if carrera and grupo and periodo:
            qs = Horarios.objects.filter(
                horario_carrera=carrera,
                horario_grupo=grupo,
                horario_periodo=periodo,
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(horario_id=self.instance.horario_id)

            if qs.exists():
                raise forms.ValidationError(
                    f'Ya existe un horario para {carrera.carrera_nombre} — '
                    f'Grupo {grupo} — Periodo {periodo}. '
                    f'Edita el existente o cambia la combinación.'
                )
        return cleaned