from django.urls import path
from django.conf import settings
from django.contrib.staticfiles.urls import static

from acceso import api_acceso, api_auth
from acceso.api_credencial import credencial_alumno
from acceso.api_horario import horario_alumno
from acceso.api_historial import historial_accesos_alumno
from . import views


urlpatterns = [
    # ─── Vistas del panel de administración ───
    path('', views.inicio, name='inicio'),

    path('alumnos', views.alumnos, name='alumnos'),
    path('alumnos/registrar_alumno', views.registrar_alumno, name='registrar_alumno'),
    path('eliminar_alumno/<int:id>', views.eliminar_alumno, name='eliminar_alumno'),
    path('alumnos/editar/<int:id>', views.editar_alumno, name='editar_alumno'),

    path('usuarios', views.usuarios, name='usuarios'),
    path('usuarios/registrar_usuario', views.registrar_usuario, name='registrar_usuario'),
    path('eliminar_usuario/<int:id>', views.eliminar_usuario, name='eliminar_usuario'),
    path('usuarios/editar/<int:id>', views.editar_usuario, name='editar_usuario'),

    path('credenciales/editar/<int:id>', views.editar_credencial, name='editar_credencial'),

    # ─── Carreras ───
    path('carreras', views.carreras, name='carreras'),
    path('carreras/registrar', views.registrar_carrera, name='registrar_carrera'),
    path('carreras/editar/<int:id>', views.editar_carrera, name='editar_carrera'),
    path('carreras/eliminar/<int:id>', views.eliminar_carrera, name='eliminar_carrera'),

    # ─── Horarios ───
    path('horarios', views.horarios, name='horarios'),
    path('horarios/carrera/<int:carrera_id>', views.horarios_por_carrera, name='horarios_por_carrera'),
    path('horarios/editar/<int:id>', views.editar_horario, name='editar_horario'),

    # ─── Lector NFC ───
    path('nfc/', views.pantalla_nfc, name='pantalla_nfc'),
    path('api/nfc/', views.api_nfc, name='api_nfc'),

    # ─── API de autenticación Flutter ───
    path('api/auth/login/', api_auth.login_alumno, name='api_login'),
    path('api/auth/reset-password/', api_auth.reset_password_alumno, name='api_reset_password'),
    path('api/auth/verificar-token/', api_auth.verificar_token, name='api_verificar_token'),

    # ─── API del alumno (Flutter) ───
    path('api/alumnos/<int:alumno_id>/acceso-hoy/', api_acceso.acceso_hoy_alumno, name='api_acceso_hoy'),
    path('api/alumnos/<int:alumno_id>/credencial/', credencial_alumno, name='api_credencial'),
    path('api/alumnos/<int:alumno_id>/horario/', horario_alumno, name='api_horario'),
    path('api/alumnos/<int:alumno_id>/accesos/', historial_accesos_alumno, name='api_historial'),   # ← NUEVO

    # ─── Registros y notificaciones (panel admin) ───
    path('registros', views.registros, name='registros'),
    path('notificaciones', views.notificaciones, name='notificaciones'),
]

# Servir archivos media en desarrollo (siempre AL FINAL)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)