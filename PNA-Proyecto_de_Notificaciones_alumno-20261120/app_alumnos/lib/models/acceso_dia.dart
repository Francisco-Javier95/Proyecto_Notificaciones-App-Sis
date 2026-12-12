/// Representa el registro de acceso del alumno para el día actual.
class AccesoDia {
  final String? horaEntrada;   // "07:15" o null
  final String? estadoEntrada; // "Puntual" | "Retardo" | null
  final String? horaSalida;    // "14:30" o null

  AccesoDia({this.horaEntrada, this.estadoEntrada, this.horaSalida});

  factory AccesoDia.fromJson(Map<String, dynamic> json) {
    return AccesoDia(
      horaEntrada: json['hora_entrada'] as String?,
      estadoEntrada: json['estado_entrada'] as String?,
      horaSalida: json['hora_salida'] as String?,
    );
  }

  /// True si hay al menos un registro (entrada o salida).
  bool get tieneRegistro => horaEntrada != null || horaSalida != null;
}