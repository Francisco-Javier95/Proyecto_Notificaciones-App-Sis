import 'package:flutter/foundation.dart';
import '../models/credencial.dart';
import '../services/credencial_service.dart';

enum EstadoCredencial { inicial, cargando, listo, error }

class CredencialProvider extends ChangeNotifier {
  final CredencialService _service;

  CredencialProvider({CredencialService? service})
      : _service = service ?? CredencialService();

  EstadoCredencial _estado = EstadoCredencial.inicial;
  Credencial? _credencial;
  String? _error;

  EstadoCredencial get estado => _estado;
  Credencial? get credencial => _credencial;
  String? get error => _error;
  bool get cargando => _estado == EstadoCredencial.cargando;

  Future<void> cargar(int alumnoId) async {
    _estado = EstadoCredencial.cargando;
    _error = null;
    notifyListeners();

    try {
      _credencial = await _service.obtenerCredencial(alumnoId);
      _estado = EstadoCredencial.listo;
    } catch (e) {
      _error = e.toString();
      _credencial = null;
      _estado = EstadoCredencial.error;
    }
    notifyListeners();
  }

  /// Permite recargar (por ejemplo, pull-to-refresh) sin parpadear a "cargando".
  Future<void> recargar(int alumnoId) async {
    try {
      _credencial = await _service.obtenerCredencial(alumnoId);
      _estado = EstadoCredencial.listo;
      _error = null;
    } catch (e) {
      _error = e.toString();
      _estado = EstadoCredencial.error;
    }
    notifyListeners();
  }
}