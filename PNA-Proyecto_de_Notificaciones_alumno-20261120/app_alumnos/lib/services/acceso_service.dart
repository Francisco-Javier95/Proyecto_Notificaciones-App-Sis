import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

import '../config/env.dart';
import '../models/acceso_dia.dart';
import '../utils/api_exception.dart';

class AccesoService {
  final http.Client _client;

  AccesoService({http.Client? client}) : _client = client ?? http.Client();

  /// GET /api/alumnos/<alumno_id>/acceso-hoy/
  /// Devuelve el acceso del día. Si no hay registro, devuelve AccesoDia vacío.
  Future<AccesoDia> obtenerAccesoHoy(int alumnoId) async {
    final uri = Uri.parse(
      '${Env.apiBaseUrl}/api/alumnos/$alumnoId/acceso-hoy/',
    );
    try {
      final response =
          await _client.get(uri).timeout(Env.apiTimeout);

      if (response.statusCode == 200) {
        final body = jsonDecode(response.body) as Map<String, dynamic>;
        final data = body['acceso'] as Map<String, dynamic>? ?? {};
        return AccesoDia.fromJson(data);
      }

      if (response.statusCode == 404) {
        return AccesoDia(); // sin registro hoy
      }

      throw ApiException(
        'No se pudo obtener el acceso del día.',
        statusCode: response.statusCode,
      );
    } on TimeoutException {
      throw ApiException('El servidor tardó demasiado. Intenta de nuevo.');
    } on SocketException {
      throw ApiException('Sin conexión al servidor. Verifica tu red.');
    }
  }
}