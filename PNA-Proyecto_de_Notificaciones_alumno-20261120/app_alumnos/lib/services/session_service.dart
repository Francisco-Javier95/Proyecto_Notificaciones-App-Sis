import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../models/alumno.dart';
import '../models/usuario.dart';

/// Servicio para guardar/leer/borrar la sesión del alumno de forma segura.
/// Usa flutter_secure_storage (Keystore en Android, Keychain en iOS).
class SessionService {
  static const _keyUsuario = 'usuario';
  static const _keyAlumno = 'alumno';
  static const _keyToken = 'token';

  final FlutterSecureStorage _storage = const FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  /// Guarda los datos de sesión tras un login exitoso.
  Future<void> guardarSesion({
    required Usuario usuario,
    required Alumno alumno,
    String? token,
  }) async {
    await _storage.write(key: _keyUsuario, value: jsonEncode(usuario.toJson()));
    await _storage.write(key: _keyAlumno, value: jsonEncode(alumno.toJson()));
    if (token != null && token.isNotEmpty) {
      await _storage.write(key: _keyToken, value: token);
    }
  }

  /// Lee el usuario guardado, o null si no hay sesión.
  Future<Usuario?> leerUsuario() async {
    final raw = await _storage.read(key: _keyUsuario);
    if (raw == null) return null;
    return Usuario.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  /// Lee el alumno guardado, o null si no hay sesión.
  Future<Alumno?> leerAlumno() async {
    final raw = await _storage.read(key: _keyAlumno);
    if (raw == null) return null;
    return Alumno.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  /// Lee el token (si el backend lo usa).
  Future<String?> leerToken() => _storage.read(key: _keyToken);

  /// Borra toda la sesión (logout).
  Future<void> cerrarSesion() async {
    await _storage.delete(key: _keyUsuario);
    await _storage.delete(key: _keyAlumno);
    await _storage.delete(key: _keyToken);
  }
}