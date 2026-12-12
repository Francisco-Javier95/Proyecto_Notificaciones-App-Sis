import 'package:flutter/foundation.dart';
import '../models/registro_acceso.dart';
import '../services/historial_service.dart';

enum EstadoHistorial { inicial, cargando, listo, error }

class HistorialProvider extends ChangeNotifier {
  final HistorialService _service;

  HistorialProvider({HistorialService? service})
      : _service = service ?? HistorialService();

  EstadoHistorial _estado = EstadoHistorial.inicial;
  List<RegistroAcceso> _accesos = [];
  String? _error;

  EstadoHistorial get estado => _estado;
  List<RegistroAcceso> get accesos => _accesos;
  String? get error => _error;
  bool get cargando => _estado == EstadoHistorial.cargando;

  Future<void> cargar(int alumnoId, {int limite = 20}) async {
    _estado = EstadoHistorial.cargando;
    _error = null;
    notifyListeners();

    try {
      _accesos = await _service.obtenerHistorial(alumnoId, limite: limite);
      _estado = EstadoHistorial.listo;
    } catch (e) {
      _error = e.toString();
      _accesos = [];
      _estado = EstadoHistorial.error;
    }
    notifyListeners();
  }

  Future<void> recargar(int alumnoId, {int limite = 20}) async {
    try {
      _accesos = await _service.obtenerHistorial(alumnoId, limite: limite);
      _estado = EstadoHistorial.listo;
      _error = null;
    } catch (e) {
      _error = e.toString();
      _estado = EstadoHistorial.error;
    }
    notifyListeners();
  }
}