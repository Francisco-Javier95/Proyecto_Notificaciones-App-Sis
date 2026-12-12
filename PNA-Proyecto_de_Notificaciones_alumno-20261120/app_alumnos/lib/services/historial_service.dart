import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

import '../config/env.dart';
import '../models/registro_acceso.dart';
import '../utils/api_exception.dart';

class HistorialService {
  final http.Client _client;

  HistorialService({http.Client? client}) : _client = client ?? http.Client();

  /// GET /api/alumnos/<alumno_id>/accesos/?limite=N
  Future<List<RegistroAcceso>> obtenerHistorial(
    int alumnoId, {
    int limite = 20,
  }) async {
    final uri = Uri.parse(
      '${Env.apiBaseUrl}/api/alumnos/$alumnoId/accesos/?limite=$limite',
    );
    try {
      final response = await _client.get(uri).timeout(Env.apiTimeout);
      final body = _parseJson(response.body);

      if (response.statusCode == 200 && body['ok'] == true) {
        final raw = (body['accesos'] as List<dynamic>?) ?? [];
        return raw
            .map((e) => RegistroAcceso.fromJson(e as Map<String, dynamic>))
            .toList();
      }

      final mensaje = (body['error'] as String?) ??
          'No se pudo obtener el historial (código ${response.statusCode}).';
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