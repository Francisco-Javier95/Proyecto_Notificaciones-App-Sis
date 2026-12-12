/// Excepción personalizada para errores de red o de negocio del backend.
/// Permite mostrar mensajes amigables en español sin exponer detalles técnicos.
class ApiException implements Exception {
  final String mensaje;
  final int? statusCode;

  ApiException(this.mensaje, {this.statusCode});

  @override
  String toString() => mensaje;
}