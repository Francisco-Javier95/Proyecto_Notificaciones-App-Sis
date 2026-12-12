import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

import '../config/env.dart';
import '../models/alumno.dart';
import '../models/usuario.dart';
import '../utils/api_exception.dart';

/// Resultado del login: usuario + alumno + token opcional.
class LoginResult {
  final Usuario usuario;
  final Alumno alumno;
  final String? token;

  LoginResult({required this.usuario, required this.alumno, this.token});
}

/// Servicio encargado de las llamadas HTTP al backend Django.
class AuthService {
  final http.Client _client;

  AuthService({http.Client? client}) : _client = client ?? http.Client();

  /// POST /api/auth/login/
  /// Envía correo + contraseña y devuelve los datos de sesión.
  Future<LoginResult> login({
    required String correo,
    required String password,
  }) async {
    final uri = Uri.parse('${Env.apiBaseUrl}/api/auth/login/');
    try {
      final response = await _client
          .post(
            uri,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'correo': correo.trim(), 'password': password}),
          )
          .timeout(Env.apiTimeout);

      return _procesarLogin(response);
    } on TimeoutException {
      throw ApiException(
        'El servidor tardó demasiado en responder. Verifica tu conexión.',
      );
    } on SocketException {
      throw ApiException(
        'No se pudo conectar al servidor. Verifica tu red e inténtalo de nuevo.',
      );
    } on http.ClientException {
      throw ApiException(
        'Error de conexión. Verifica tu red e inténtalo de nuevo.',
      );
    }
  }

  LoginResult _procesarLogin(http.Response response) {
    final body = _parseJson(response.body);

    // Tu backend devuelve 'ok', pero por compatibilidad aceptamos 'success' también
    final exito = body['ok'] == true || body['success'] == true;

    if (response.statusCode == 200 && exito) {
      final usuarioJson = body['usuario'] as Map<String, dynamic>?;
      final alumnoJson = body['alumno'] as Map<String, dynamic>?;
      if (usuarioJson == null || alumnoJson == null) {
        throw ApiException(
          'Respuesta del servidor inválida. Contacta al administrador.',
        );
      }
      return LoginResult(
        usuario: Usuario.fromJson(usuarioJson),
        alumno: Alumno.fromJson(alumnoJson),
        token: body['token'] as String?,
      );
    }

    // Errores: el backend manda { ok: false, error: "...", errores: {...} }
    String? mensajeDetallado;
    final errores = body['errores'];
    if (errores is Map<String, dynamic> && errores.isNotEmpty) {
      final partes = <String>[];
      errores.forEach((campo, lista) {
        if (lista is List && lista.isNotEmpty) {
          partes.add('${_nombreCampo(campo)}: ${lista.first}');
        }
      });
      if (partes.isNotEmpty) mensajeDetallado = partes.join('\n');
    }

    final mensaje = mensajeDetallado
        ?? (body['error'] ?? body['detail'] ?? body['mensaje']) as String?
        ?? _mensajePorStatus(response.statusCode);
    throw ApiException(mensaje, statusCode: response.statusCode);
  }

  String _nombreCampo(String campo) {
    switch (campo) {
      case 'correo': return 'Correo';
      case 'curp': return 'CURP';
      case 'matricula': return 'Matrícula';
      case 'password': return 'Contraseña';
      case 'password2': return 'Confirmar contraseña';
      default: return campo;
    }
  }

  /// POST /api/auth/reset-password/
  /// Envía correo, CURP, matrícula, nueva contraseña y confirmación.
  Future<void> resetPassword({
    required String correo,
    required String curp,
    required String matricula,
    required String nuevaPassword,
    required String confirmarPassword,
  }) async {
    final uri = Uri.parse('${Env.apiBaseUrl}/api/auth/reset-password/');
    try {
      final response = await _client
          .post(
            uri,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({
              'correo': correo.trim(),
              'curp': curp.trim().toUpperCase(),
              'matricula': matricula.trim(),
              'nueva_password': nuevaPassword,
              'confirmar_password': confirmarPassword,
            }),
          )
          .timeout(Env.apiTimeout);

      _procesarReset(response);
    } on TimeoutException {
      throw ApiException(
        'El servidor tardó demasiado en responder. Verifica tu conexión.',
      );
    } on SocketException {
      throw ApiException(
        'No se pudo conectar al servidor. Verifica tu red e inténtalo de nuevo.',
      );
    } on http.ClientException {
      throw ApiException(
        'Error de conexión. Verifica tu red e inténtalo de nuevo.',
      );
    }
  }

  void _procesarReset(http.Response response) {
    final body = _parseJson(response.body);

    if (response.statusCode == 200 && body['success'] == true) {
      return; // éxito
    }

    final mensaje = (body['error'] ?? body['detail'] ?? body['mensaje'])
            as String? ??
        _mensajePorStatus(response.statusCode);
    throw ApiException(mensaje, statusCode: response.statusCode);
  }

  Map<String, dynamic> _parseJson(String raw) {
    try {
      final decoded = jsonDecode(raw);
      if (decoded is Map<String, dynamic>) return decoded;
      return {};
    } catch (_) {
      return {};
    }
  }

  String _mensajePorStatus(int status) {
    switch (status) {
      case 400:
        return 'Datos inválidos. Revisa los campos e inténtalo de nuevo.';
      case 401:
        return 'Correo o contraseña incorrectos.';
      case 403:
        return 'No tienes permiso para realizar esta acción.';
      case 404:
        return 'Recurso no encontrado en el servidor.';
      case 500:
        return 'Error interno del servidor. Contacta al administrador.';
      default:
        return 'Ocurrió un error inesperado (código $status).';
    }
  }
}