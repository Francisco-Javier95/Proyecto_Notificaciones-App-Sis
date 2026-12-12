class Alumno {
  final int alumnoId;
  final String nombreCompleto;
  final String matricula;
  final String? foto;
  final String? grupo;
  final int? periodo;
  final String? carrera;
  final String? estado;
  final String? telefonoTutor; // NUEVO

  Alumno({
    required this.alumnoId,
    required this.nombreCompleto,
    required this.matricula,
    this.foto,
    this.grupo,
    this.periodo,
    this.carrera,
    this.estado,
    this.telefonoTutor,
  });

  factory Alumno.fromJson(Map<String, dynamic> json) {
    return Alumno(
      alumnoId: json['alumno_id'] as int,
      nombreCompleto: (json['nombre_completo'] ?? '') as String,
      matricula: (json['matricula'] ?? '') as String,
      foto: json['foto'] as String?,
      grupo: json['grupo'] as String?,
      periodo: json['periodo'] as int?,
      carrera: json['carrera'] as String?,
      estado: json['estado'] as String?,
      telefonoTutor: json['telefono_tutor'] as String?,
    );
  }

  Map<String, dynamic> toJson() => {
        'alumno_id': alumnoId,
        'nombre_completo': nombreCompleto,
        'matricula': matricula,
        'foto': foto,
        'grupo': grupo,
        'periodo': periodo,
        'carrera': carrera,
        'estado': estado,
        'telefono_tutor': telefonoTutor,
      };
}