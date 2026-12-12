/// Un registro individual de acceso (entrada/salida de un día).
class RegistroAcceso {
  final int registroId;
  final DateTime fecha;
  final String? horaEntrada;
  final String? horaSalida;
  final String estado; // Permitido | Retardo | Denegado

  RegistroAcceso({
    required this.registroId,
    required this.fecha,
    this.horaEntrada,
    this.horaSalida,
    required this.estado,
  });

  factory RegistroAcceso.fromJson(Map<String, dynamic> json) {
    return RegistroAcceso(
      registroId: json['registro_id'] as int,
      fecha: DateTime.parse(json['fecha'] as String),
      horaEntrada: json['hora_entrada'] as String?,
      horaSalida: json['hora_salida'] as String?,
      estado: (json['estado'] ?? 'Desconocido') as String,
    );
  }

  /// Nombre del día en español (LUNES, MARTES, ...).
  String get diaSemana {
    const nombres = [
      'LUNES', 'MARTES', 'MIÉRCOLES', 'JUEVES',
      'VIERNES', 'SÁBADO', 'DOMINGO',
    ];
    return nombres[fecha.weekday - 1];
  }

  /// Fecha formateada como "26/11/2026".
  String get fechaFormateada {
    final d = fecha.day.toString().padLeft(2, '0');
    final m = fecha.month.toString().padLeft(2, '0');
    return '$d/$m/${fecha.year}';
  }
}