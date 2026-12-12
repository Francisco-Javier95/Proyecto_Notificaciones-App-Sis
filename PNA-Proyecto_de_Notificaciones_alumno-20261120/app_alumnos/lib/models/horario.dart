import 'dia_horario.dart';

/// Modelo con el horario completo del alumno.
class Horario {
  final int horarioId;
  final String horarioNombre;
  final String? carrera;
  final int? grado;
  final String? grupo;
  final int toleranciaMin;
  final int retardoMin;
  final List<DiaHorario> dias;

  Horario({
    required this.horarioId,
    required this.horarioNombre,
    this.carrera,
    this.grado,
    this.grupo,
    required this.toleranciaMin,
    required this.retardoMin,
    required this.dias,
  });

  factory Horario.fromJson(Map<String, dynamic> json) {
    final diasRaw = (json['dias'] as List<dynamic>?) ?? [];
    return Horario(
      horarioId: json['horario_id'] as int,
      horarioNombre: (json['horario_nombre'] ?? '') as String,
      carrera: json['carrera'] as String?,
      grado: json['grado'] as int?,
      grupo: json['grupo'] as String?,
      toleranciaMin: (json['tolerancia_min'] ?? 15) as int,
      retardoMin: (json['retardo_min'] ?? 5) as int,
      dias: diasRaw
          .map((e) => DiaHorario.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}