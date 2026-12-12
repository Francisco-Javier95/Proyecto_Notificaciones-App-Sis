from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST, require_GET
# from django.http import HttpResponse
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from acceso.services.lector_nfc import procesar_lectura_nfc
from django.contrib import messages

from django import forms

from django.contrib.auth.hashers import make_password
from .templates.acceso.formularios import AlumnoForm, UsuarioForm, CarreraForm, HorarioForm
from acceso.models import Alumnos, Usuarios, Credenciales, Privilegios, Carreras, Horarios

from acceso.services.horarios import generar_horarios_para_carrera
from acceso.services.horario_alumno import actualizar_horario_alumno

from acceso.models import Registros, Notificaciones

from itertools import groupby
from django.core.paginator import Paginator
from django.db.models import Count

# acceso/views.py (fragmento)
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.shortcuts import render

from acceso.services.lector_nfc import procesar_lectura_nfc

def registros(request):
    lista = (
        Registros.objects
        .select_related('registro_alumno')
        .order_by('-registro_fecha', '-registro_id')[:200]
    )
    return render(request, 'acceso/registros/index.html', {'registros': lista})

def notificaciones(request):
    lista = (
        Notificaciones.objects
        .select_related('notificacion_alumno', 'notificacion_registro')
        .order_by('-notificacion_fecha_envio')[:200]
    )
    return render(request, 'acceso/notificaciones/index.html',
                  {'notificaciones': lista})

# Create your views here.
def inicio(request):
    return render(request, 'paginas/inicio.html')

def nosotros(request):
    return render(request, 'paginas/nosotros.html')

# CRUD de alumnos
def alumnos(request):
    alumnos = Alumnos.objects.all()
    print(alumnos)
    return render(request, 'acceso/index.html', {'alumnos': alumnos})

def registrar_alumno(request):
    if request.method == 'POST':
        formulario = AlumnoForm(request.POST, request.FILES)

        if formulario.is_valid():
            try:
                with transaction.atomic():
                    datos = formulario.cleaned_data

                    # ----- Crear la credencial del alumno -----
                    # Ajustar los campos según la tabla de Credenciales
                    credencial = Credenciales.objects.create(
                        creden_codigo = datos['alumno_matricula'],
                        creden_contrasenia = datos['alumno_curp'],
                        creden_activo = 1
                    )

                    # ----- Crear Usuario -----
                    privilegio_estudiante = Privilegios.objects.get(privilegio_id = 4)

                    usuario = Usuarios.objects.create(
                        usuario_nombre = datos['alumno_nombre'],
                        usuario_a_paterno = datos['alumno_a_paterno'],
                        usuario_a_materno = datos['alumno_a_materno'],
                        usuario_correo = datos['alumno_correo'],
                        usuario_contrasenia = make_password(datos['alumno_curp']), # Cifrar la contraseña con el hash de Django

                        usuario_privilegio = privilegio_estudiante,
                        usuario_activo = 1
                    )

                    # ----- Crear Alumno y enlazar FKs -----
                    alumno = formulario.save(commit = False)
                    alumno.alumno_credencial = credencial
                    alumno.alumno_usuario = usuario
                    alumno.save()

                    actualizar_horario_alumno(alumno)


                messages.success(request, 'Alumno registrado exitosamente, incluido credencial y usuario')
                return redirect('alumnos')
            
            except Exception as e:
                # Si algo falla, transaction.atomic revierte todo
                messages.error(request, f"Error al interntar registrar el alumno: {e}")
                return render(request, 'acceso/registrar_alumno.html', {'formulario': formulario})

        # Formulario inválido -> se vuelve a mostrar con errores
        return render(request, 'acceso/registrar_alumno.html', {'formulario': formulario})
    
    # a = Alumnos.objects.latest('alumno_id')
    # print(a.alumno_nombre, a.alumno_credencial.creden_codigo, a.alumno_usuario.usuario_correo)
    # print(a.alumno_usuario.usuario_privilegio_id)
    # print(a.alumno_usuario.usuario_activo)

    # GET
    formulario = AlumnoForm()
    return render(request, 'acceso/registrar_alumno.html', {'formulario': formulario})    


class tiposDeDocumentos(forms.Form):
    documento = forms.FileField(
        widget=forms.FileInput(attrs={
            'accept': '.pdf,.doc,.docx,application/pdf,application/msword'
        })
    )

def editar_alumno(request, id):
    alumno = Alumnos.objects.get(alumno_id=id)
    curp_original = alumno.alumno_curp

    formulario = AlumnoForm(
        request.POST or None,
        request.FILES or None,
        instance=alumno,
    )

    if formulario.is_valid() and request.POST:
        try:
            with transaction.atomic():
                # 1) Guardar el alumno
                alumno_guardado = formulario.save()

                actualizar_horario_alumno(alumno_guardado)


                # 2) Sincronizar matrícula -> credencial
                if alumno_guardado.alumno_credencial:
                    cred = alumno_guardado.alumno_credencial
                    if cred.creden_codigo != alumno_guardado.alumno_matricula:
                        cred.creden_codigo = alumno_guardado.alumno_matricula
                        cred.save(update_fields=['creden_codigo'])

                    # 3) Si la CURP cambió, actualizar también la contraseña
                    #    de la credencial (que guarda la CURP en claro).
                    if curp_original != alumno_guardado.alumno_curp:
                        cred.creden_contrasenia = alumno_guardado.alumno_curp
                        cred.save(update_fields=['creden_contrasenia'])

                # 4) Sincronizar alumno -> usuario
                usuario = alumno_guardado.alumno_usuario
                if usuario:
                    usuario.usuario_nombre    = alumno_guardado.alumno_nombre
                    usuario.usuario_a_paterno = alumno_guardado.alumno_a_paterno
                    usuario.usuario_a_materno = alumno_guardado.alumno_a_materno
                    usuario.usuario_correo    = alumno_guardado.alumno_correo

                    # Si la CURP cambió, hashear y actualizar la contraseña del usuario
                    if curp_original != alumno_guardado.alumno_curp:
                        usuario.usuario_contrasenia = make_password(alumno_guardado.alumno_curp)

                    usuario.save(update_fields=[
                        'usuario_nombre',
                        'usuario_a_paterno',
                        'usuario_a_materno',
                        'usuario_correo',
                        'usuario_contrasenia',
                    ])

            messages.success(request, 'Alumno actualizado correctamente.')
            return redirect('alumnos')

        except Exception as e:
            messages.error(request, f'Error al actualizar el alumno: {e}')
            return render(request, 'acceso/editar_alumno.html',
                          {'formulario': formulario})

    return render(request, 'acceso/editar_alumno.html', {'formulario': formulario})

@require_POST
def eliminar_alumno(request, id):
    alumno = Alumnos.objects.get(alumno_id = id)
    try:
        with transaction.atomic():
            usuario = alumno.alumno_usuario
            credencial = alumno.alumno_credencial

            alumno.delete()

            if usuario:
                usuario.delete()
            if credencial:
                credencial.delete()

        messages.success(request, 'Alumno, usuario y credencial eliminados exitosamente')

    except Exception as e:
        messages.error(request, f'Error al eliminar el alumno: {e}')
    
    return redirect('alumnos')


# CRUD de usuarios
def usuarios(request):
    usuarios = Usuarios.objects.all()
    print(usuarios)
    return render(request, 'paginas/usuarios.html', {'usuarios': usuarios})

def registrar_usuario(request):
    if request.method == 'POST':
        formulario = UsuarioForm(request.POST, request.FILES)

        if formulario.is_valid():
            try:
                with transaction.atomic():
                    formulario.save() # clean_usuario_contrasenia ya hashea

                messages.success(request, 'Usuario registrado exitosamente')
                return redirect('usuarios')
            
            except Exception as e:
                # Si algo falla, transaction.atomic revierte todo
                messages.error(request, f"Error al interntar registrar el usuario: {e}")
                return render(request, 'acceso/registrar_usuario.html', {'formulario': formulario})

        # Formulario inválido -> se vuelve a mostrar con errores
        return render(request, 'acceso/registrar_usuario.html', {'formulario': formulario})
    
    # GET
    formulario = UsuarioForm()
    return render(request, 'acceso/registrar_usuario.html', {'formulario': formulario})

def editar_usuario(request, id):
    usuario = Usuarios.objects.get(usuario_id = id)

    if usuario.usuario_privilegio_id == 1:
        messages.error(request, 'El Super Administrador no puede editarse desde este modúlo.')
        return redirect('usuarios')
    
    formulario = UsuarioForm(request.POST or None, request.FILES or None, instance = usuario)
    if formulario.is_valid() and request.POST:
        try:
            with transaction.atomic():
                usuario_guardado = formulario.save()

                # Si es estudiante (nivel 4), sincronizar con Alumnos
                if usuario_guardado.usuario_privilegio_id == 4:
                    alumno = Alumnos.objects.filter(alumno_usuario = usuario_guardado).first()
                    if alumno:
                        alumno.alumno_nombre = usuario_guardado.usuario_nombre
                        alumno.alumno_a_paterno = usuario_guardado.usuario_a_paterno
                        alumno.alumno_a_materno = usuario_guardado.usuario_a_materno
                        alumno.alumno_correo = usuario_guardado.usuario_correo
                        alumno.save()

            messages.success(request, 'Usuario actualizado correctamente.')
            return redirect('usuarios')

        except Exception as e:
            messages.error(request, f'Error al actualizar el usuario: {e}')
            return render(request, 'acceso/editar_usuario.html', {'formulario': formulario})
        
    return render(request, 'acceso/editar_usuario.html', {'formulario': formulario})

@require_POST
def eliminar_usuario(request, id):
    usuario = Usuarios.objects.get(usuario_id = id)

    if usuario.usuario_privilegio_id in (1, 4):
        messages.error(request, 'Este usuario no se puede eliminar directamente')
        return redirect('usuarios')

    try:
        with transaction.atomic():
            # Si tuviera un alumno vinculado, eliminarlo primero
            alumno = Alumnos.objects.filter(alumno_usuario = usuario).first()
            if alumno:
                alumno.delete()
            usuario.delete()
        messages.success(request, 'Usuario eliminando correctamente.')
    except Exception as e:
        messages.error(request, f'Error al eliminar el usuario: {e}') 
        
    return redirect('usuarios')


def editar_credencial(request, id):
    """
    Edita los datos de una credencial (código, contraseña y estado activo).
    NO toca los datos del alumno.
    """
    credencial = Credenciales.objects.get(creden_id=id)

    if request.method == 'POST':
        codigo = request.POST.get('creden_codigo', '').strip()
        contrasenia = request.POST.get('creden_contrasenia', '').strip()
        activo = request.POST.get('creden_activo', '1')

        errores = []
        if not codigo:
            errores.append('El código es obligatorio.')
        if not contrasenia:
            errores.append('La contraseña es obligatoria.')

        # Validar unicidad del código (excluyendo la propia credencial)
        if codigo and Credenciales.objects.filter(
            creden_codigo=codigo
        ).exclude(creden_id=credencial.creden_id).exists():
            errores.append('Ya existe otra credencial con ese código.')

        if errores:
            for e in errores:
                messages.error(request, e)
            return render(request, 'acceso/editar_credencial.html', {
                'credencial': credencial,
            })

        try:
            with transaction.atomic():
                credencial.creden_codigo = codigo
                credencial.creden_contrasenia = contrasenia
                credencial.creden_activo = int(activo)
                credencial.save(update_fields=[
                    'creden_codigo',
                    'creden_contrasenia',
                    'creden_activo',
                ])

            messages.success(
                request,
                'Credencial actualizada correctamente. '
                'Los datos del alumno no fueron modificados.'
            )
            return redirect('alumnos')

        except Exception as e:
            messages.error(request, f'Error al actualizar la credencial: {e}')
            return render(request, 'acceso/editar_credencial.html', {
                'credencial': credencial,
            })

    # GET
    return render(request, 'acceso/editar_credencial.html', {
        'credencial': credencial,
    })



# ========= CRUD de carrera =========

def carreras(request):
    lista = (
        Carreras.objects
        .annotate(num_alumnos=Count('alumnos'))
        .order_by('carrera_id')
    )

    paginator = Paginator(lista, 6)   # 6 por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'acceso/carreras/index.html', {
        'page_obj': page_obj,
    })


def registrar_carrera(request):
    if request.method == 'POST':
        formulario = CarreraForm(request.POST)

        if formulario.is_valid():
            try:
                with transaction.atomic():
                    carrera = formulario.save()
                    creados = generar_horarios_para_carrera(carrera)

                messages.success(
                    request,
                    f'Carrera registrada. Se crearon {len(creados)} horarios.'
                )
                return redirect('carreras')

            except Exception as e:
                messages.error(request, f'Error al registrar la carrera: {e}')
                return render(request, 'acceso/carreras/registrar.html',
                              {'formulario': formulario})

        return render(request, 'acceso/carreras/registrar.html',
                      {'formulario': formulario})

    formulario = CarreraForm()
    return render(request, 'acceso/carreras/registrar.html',
                  {'formulario': formulario})


def editar_carrera(request, id):
    carrera = Carreras.objects.get(carrera_id=id)
    formulario = CarreraForm(request.POST or None, instance=carrera)

    if formulario.is_valid() and request.POST:
        try:
            with transaction.atomic():
                carrera_guardada = formulario.save()
                # Regenerar/crear horarios faltantes según los nuevos parámetros
                creados = generar_horarios_para_carrera(carrera_guardada)

            messages.success(
                request,
                f'Carrera actualizada. Se crearon {len(creados)} horarios nuevos.'
            )
            return redirect('carreras')

        except Exception as e:
            messages.error(request, f'Error al actualizar la carrera: {e}')
            return render(request, 'acceso/carreras/editar.html',
                          {'formulario': formulario})

    return render(request, 'acceso/carreras/editar.html',
                  {'formulario': formulario})


@require_POST
def eliminar_carrera(request, id):
    carrera = Carreras.objects.get(carrera_id=id)

    # ¿Tiene alumnos?
    if Alumnos.objects.filter(alumno_carrera=carrera).exists():
        messages.error(
            request,
            'No se puede eliminar: hay alumnos asignados a esta carrera.'
        )
        return redirect('carreras')

    # ¿Tiene horarios?
    if Horarios.objects.filter(horario_carrera=carrera).exists():
        messages.error(
            request,
            'No se puede eliminar: tiene horarios asociados. '
            'Elimínalos primero o reasigna a los alumnos.'
        )
        return redirect('carreras')

    try:
        with transaction.atomic():
            carrera.delete()
        messages.success(request, 'Carrera eliminada correctamente.')
    except Exception as e:
        messages.error(request, f'Error al eliminar la carrera: {e}')

    return redirect('carreras')




# ======== CRUD horarios ========
def horarios(request, carrera_id=None):
    carrera_id = carrera_id or request.GET.get('carrera')

    qs = Horarios.objects.select_related('horario_carrera').all()
    if carrera_id:
        qs = qs.filter(horario_carrera_id=carrera_id)
    qs = qs.order_by('horario_carrera_id', 'horario_id')
    return render(request, 'acceso/horarios/index.html', {
        'horarios': qs,
        'carreras': Carreras.objects.all().order_by('carrera_id'),
        'carrera_seleccionada': int(carrera_id) if carrera_id else None,
    })

def horarios_por_carrera(request, carrera_id):
    carrera = Carreras.objects.get(carrera_id=carrera_id)

    horarios = (
        Horarios.objects
        .filter(horario_carrera=carrera)
        .order_by('horario_grupo', 'horario_periodo')
    )

    # Agrupar por letra de grupo (A, B, C, D) según horario_grupo
    grupos = {}
    for h in horarios:
        letra = h.horario_grupo or '?'   # ← AQUÍ el cambio
        grupos.setdefault(letra, []).append(h)
    grupos = dict(sorted(grupos.items()))

    # Grupo seleccionado (por GET o el primero)
    grupo_sel = request.GET.get('grupo', next(iter(grupos), None))
    page_number = request.GET.get('page')

    horarios_grupo = grupos.get(grupo_sel, [])
    paginator = Paginator(horarios_grupo, 12)   # 12 por página
    page_obj = paginator.get_page(page_number)

    return render(request, 'acceso/horarios/index.html', {
        'carrera': carrera,
        'grupos': grupos,
        'grupo_seleccionado': grupo_sel,
        'page_obj': page_obj,
    })

def editar_horario(request, id):
    from django.db import IntegrityError

    horario = Horarios.objects.get(horario_id=id)

    if request.method == 'POST':
        formulario = HorarioForm(request.POST, instance=horario)
        if formulario.is_valid():
            try:
                formulario.save()
                messages.success(request, 'Horario actualizado correctamente.')
                return redirect(
                    'horarios_por_carrera',
                    carrera_id=horario.horario_carrera_id,
                )
            except IntegrityError:
                messages.error(
                    request,
                    'Ya existe otro horario con esa carrera, grupo y periodo.'
                )
    else:
        formulario = HorarioForm(instance=horario)

    # Pre-resolvemos los BoundField para el template (día → entrada/salida)
    dias = [
        ('Lunes',     formulario['horario_en_horario_l'],  formulario['horario_sa_horario_l']),
        ('Martes',    formulario['horario_en_horario_m'],  formulario['horario_sa_horario_m']),
        ('Miércoles', formulario['horario_en_horario_mi'], formulario['horario_sa_horario_mi']),
        ('Jueves',    formulario['horario_en_horario_j'],  formulario['horario_sa_horario_j']),
        ('Viernes',   formulario['horario_en_horario_v'],  formulario['horario_sa_horario_v']),
    ]

    return render(request, 'acceso/horarios/editar.html', {
        'formulario': formulario,
        'horario': horario,
        'dias': dias,
    })



@require_GET
def pantalla_nfc(request):
    """Pantalla que se muestra en el monitor junto al lector NFC."""
    return render(request, 'acceso/nfc/pantalla.html')


@csrf_exempt
@require_POST
def api_nfc(request):
    """
    Endpoint que consume la barra lateral (y el lector HID).
    Body: {"codigo": "..."}
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'JSON inválido'}, status=400)

    codigo = (payload.get('codigo') or '').strip()
    if not codigo:
        return JsonResponse({'ok': False, 'error': 'Código vacío'}, status=400)

    try:
        resultado = procesar_lectura_nfc(codigo, canal='nfc')
        resultado['ok'] = True
        return JsonResponse(resultado)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'ok': False, 'error': str(e)}, status=500)