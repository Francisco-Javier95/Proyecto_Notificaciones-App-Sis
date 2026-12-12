/// Modelo que representa al usuario autenticado.
/// Solo contiene campos NO sensibles (nunca el hash de la contraseña).
class Usuario {
  final int usuarioId;
  final String nombre;
  final String correo;

  Usuario({
    required this.usuarioId,
    required this.nombre,
    required this.correo,
  });

  factory Usuario.fromJson(Map<String, dynamic> json) {
    return Usuario(
      usuarioId: json['usuario_id'] as int,
      nombre: (json['nombre'] ?? '') as String,
      correo: (json['correo'] ?? '') as String,
    );
  }

  Map<String, dynamic> toJson() => {
        'usuario_id': usuarioId,
        'nombre': nombre,
        'correo': correo,
      };
}