import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

import '../config/env.dart';
import '../models/credencial.dart';
import '../utils/api_exception.dart';

class CredencialService {
  final http.Client _client;

  CredencialService({http.Client? client}) : _client = client ?? http.Client();

  /// GET /api/alumnos/<alumno_id>/credencial/
  Future<Credencial> obtenerCredencial(int alumnoId) async {
    final uri = Uri.parse('${Env.apiBaseUrl}/api/alumnos/$alumnoId/credencial/');
    try {
      final response = await _client.get(uri).timeout(Env.apiTimeout);

      final body = _parseJson(response.body);

      if (response.statusCode == 200 && body['ok'] == true) {
        final data = body['credencial'] as Map<String, dynamic>?;
        if (data == null) {
          throw ApiException(
            'Respuesta del servidor inválida. Contacta al administrador.',
          );
        }
        return Credencial.fromJson(data);
      }

      final mensaje = (body['error'] as String?) ??
          'No se pudo obtener la credencial (código ${response.statusCode}).';
      throw ApiException(mensaje, statusCode: response.statusCode);
    } on TimeoutException {
      throw ApiException('El servidor tardó demasiado. Intenta de nuevo.');
    } on SocketException {
      throw ApiException('Sin conexión al servidor. Verifica tu red.');
    } on http.ClientException {
      throw ApiException('Error de conexión. Verifica tu red.');
    }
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
}