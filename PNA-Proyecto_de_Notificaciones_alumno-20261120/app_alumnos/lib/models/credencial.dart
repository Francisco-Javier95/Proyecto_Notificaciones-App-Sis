import '../config/env.dart';

/// Modelo con todos los datos que se muestran en la credencial del alumno.
/// NO contiene datos de login ni hash de contraseña.
class Credencial {
  final int alumnoId;
  final String nombreCompleto;
  final String matricula;
  final String curp;
  final String noSocial;
  final String alergia;
  final String? tipoSangre;
  final String? telefonoTutor;
  final String? foto;        // ruta relativa, ej. /media/imagenes/x.jpg
  final String? carrera;
  final String? grupo;
  final int? periodo;
  final bool credenActivo;   // estado de la CREDENCIAL (no del alumno)
  final String? credenCodigo;
  final String institucion;

  Credencial({
    required this.alumnoId,
    required this.nombreCompleto,
    required this.matricula,
    required this.curp,
    required this.noSocial,
    required this.alergia,
    this.tipoSangre,
    this.telefonoTutor,
    this.foto,
    this.carrera,
    this.grupo,
    this.periodo,
    required this.credenActivo,
    this.credenCodigo,
    required this.institucion,
  });

  factory Credencial.fromJson(Map<String, dynamic> json) {
    return Credencial(
      alumnoId: json['alumno_id'] as int,
      nombreCompleto: (json['nombre_completo'] ?? '') as String,
      matricula: (json['matricula'] ?? '') as String,
      curp: (json['curp'] ?? '') as String,
      noSocial: (json['no_social'] ?? '') as String,
      alergia: (json['alergia'] ?? 'Ninguna') as String,
      tipoSangre: json['tipo_sangre'] as String?,
      telefonoTutor: json['telefono_tutor'] as String?,
      foto: json['foto'] as String?,
      carrera: json['carrera'] as String?,
      grupo: json['grupo'] as String?,
      periodo: json['periodo'] as int?,
      credenActivo: json['creden_activo'] == true,
      credenCodigo: json['creden_codigo'] as String?,
      institucion: (json['institucion'] ?? 'Universidad Tecnológica de Tlaxcala') as String,
    );
  }

  /// URL absoluta de la foto, lista para `Image.network`.
  /// Si `foto` ya viene con `http`, se respeta; si no, se antepone la base.
  String? get fotoUrlCompleta {
    if (foto == null || foto!.isEmpty) return null;
    if (foto!.startsWith('http')) return foto;
    final base = Env.apiBaseUrl;
    return '$base${foto!.startsWith('/') ? '' : '/'}$foto';
  }
}