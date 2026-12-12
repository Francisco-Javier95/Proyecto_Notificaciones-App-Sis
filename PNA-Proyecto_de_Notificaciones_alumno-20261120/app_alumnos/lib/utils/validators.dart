/// Validadores reutilizables en los formularios.
class Validators {
  /// Valida que un campo no esté vacío.
  static String? requerido(String? value, String nombreCampo) {
    if (value == null || value.trim().isEmpty) {
      return 'El campo $nombreCampo es obligatorio';
    }
    return null;
  }

  /// Valida formato de correo electrónico.
  static String? email(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'El correo es obligatorio';
    }
    final regex = RegExp(r'^[\w\.\-]+@[\w\-]+\.[\w\.\-]+$');
    if (!regex.hasMatch(value.trim())) {
      return 'Ingresa un correo válido';
    }
    return null;
  }

  /// Valida CURP: 18 caracteres alfanuméricos (mayúsculas).
  static String? curp(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'La CURP es obligatoria';
    }
    final regex = RegExp(r'^[A-Z0-9]{18}$');
    if (!regex.hasMatch(value.trim().toUpperCase())) {
      return 'La CURP debe tener 18 caracteres alfanuméricos';
    }
    return null;
  }

  /// Valida matrícula: al menos 1 carácter, máximo 12 (según schema).
  static String? matricula(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'La matrícula es obligatoria';
    }
    if (value.trim().length > 12) {
      return 'La matrícula no puede exceder 12 caracteres';
    }
    return null;
  }

  /// Valida contraseña: mínimo 8 caracteres.
  static String? password(String? value) {
    if (value == null || value.isEmpty) {
      return 'La contraseña es obligatoria';
    }
    if (value.length < 8) {
      return 'La contraseña debe tener al menos 8 caracteres';
    }
    return null;
  }
}