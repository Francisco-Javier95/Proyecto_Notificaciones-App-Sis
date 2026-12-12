import 'package:flutter_dotenv/flutter_dotenv.dart';

/// Clase centralizada para acceder a las variables de entorno.
/// Evita tener strings "mágicos" dispersos en el código.
class Env {
  static String get apiBaseUrl {
    final url = dotenv.env['API_BASE_URL'];
    if (url == null || url.isEmpty) {
      throw Exception('API_BASE_URL no está definida en .env');
    }
    return url;
  }

  static Duration get apiTimeout => Duration(
        seconds: int.tryParse(dotenv.env['API_TIMEOUT_SECONDS'] ?? '15') ?? 15,
      );
}