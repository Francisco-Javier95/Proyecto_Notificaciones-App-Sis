/// Un día de la semana con su hora de entrada y salida.
class DiaHorario {
  final String dia;
  final String? entrada;
  final String? salida;

  DiaHorario({required this.dia, this.entrada, this.salida});

  factory DiaHorario.fromJson(Map<String, dynamic> json) {
    return DiaHorario(
      dia: (json['dia'] ?? '') as String,
      entrada: json['entrada'] as String?,
      salida: json['salida'] as String?,
    );
  }
}