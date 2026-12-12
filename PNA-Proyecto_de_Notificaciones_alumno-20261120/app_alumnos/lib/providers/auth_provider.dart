import 'package:flutter/foundation.dart';
import '../models/alumno.dart';
import '../models/usuario.dart';
import '../services/auth_service.dart';
import '../services/session_service.dart';

/// Estados posibles del proceso de autenticación.
enum EstadoAuth { inicial, cargando, autenticado, error }

/// Provider que centraliza el estado de autenticación.
class AuthProvider extends ChangeNotifier {
  final AuthService _authService;
  final SessionService _sessionService;

  EstadoAuth _estado = EstadoAuth.inicial;
  String? _error;
  Usuario? _usuario;
  Alumno? _alumno;

  AuthProvider({AuthService? authService, SessionService? sessionService})
      : _authService = authService ?? AuthService(),
        _sessionService = sessionService ?? SessionService();

  EstadoAuth get estado => _estado;
  String? get error => _error;
  Usuario? get usuario => _usuario;
  Alumno? get alumno => _alumno;
  bool get cargando => _estado == EstadoAuth.cargando;

  /// Intenta iniciar sesión. Devuelve true si tuvo éxito.
  Future<bool> login(String correo, String password) async {
    _estado = EstadoAuth.cargando;
    _error = null;
    notifyListeners();

    try {
      final resultado = await _authService.login(
        correo: correo,
        password: password,
      );
      await _sessionService.guardarSesion(
        usuario: resultado.usuario,
        alumno: resultado.alumno,
        token: resultado.token,
      );
      _usuario = resultado.usuario;
      _alumno = resultado.alumno;
      _estado = EstadoAuth.autenticado;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString();
      _estado = EstadoAuth.error;
      notifyListeners();
      return false;
    }
  }

  /// Restablece la contraseña. Devuelve true si tuvo éxito.
  Future<bool> restablecerPassword({
    required String correo,
    required String curp,
    required String matricula,
    required String nuevaPassword,
    required String confirmarPassword,
  }) async {
    _estado = EstadoAuth.cargando;
    _error = null;
    notifyListeners();

    try {
      await _authService.resetPassword(
        correo: correo,
        curp: curp,
        matricula: matricula,
        nuevaPassword: nuevaPassword,
        confirmarPassword: confirmarPassword,
      );
      _estado = EstadoAuth.inicial;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString();
      _estado = EstadoAuth.error;
      notifyListeners();
      return false;
    }
  }

  /// Cierra la sesión local.
  Future<void> logout() async {
    await _sessionService.cerrarSesion();
    _usuario = null;
    _alumno = null;
    _estado = EstadoAuth.inicial;
    notifyListeners();
  }

  /// Limpia el error para que el SnackBar no se repita.
  void limpiarError() {
    _error = null;
    if (_estado == EstadoAuth.error) _estado = EstadoAuth.inicial;
    notifyListeners();
  }
}