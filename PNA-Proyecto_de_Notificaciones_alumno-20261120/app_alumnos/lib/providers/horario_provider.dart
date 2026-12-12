import 'package:flutter/foundation.dart';
import '../models/horario.dart';
import '../services/horario_service.dart';

enum EstadoHorario { inicial, cargando, listo, error }

class HorarioProvider extends ChangeNotifier {
  final HorarioService _service;

  HorarioProvider({HorarioService? service})
      : _service = service ?? HorarioService();

  EstadoHorario _estado = EstadoHorario.inicial;
  Horario? _horario;
  String? _error;

  EstadoHorario get estado => _estado;
  Horario? get horario => _horario;
  String? get error => _error;
  bool get cargando => _estado == EstadoHorario.cargando;

  Future<void> cargar(int alumnoId) async {
    _estado = EstadoHorario.cargando;
    _error = null;
    notifyListeners();

    try {
      _horario = await _service.obtenerHorario(alumnoId);
      _estado = EstadoHorario.listo;
    } catch (e) {
      _error = e.toString();
      _horario = null;
      _estado = EstadoHorario.error;
    }
    notifyListeners();
  }

  Future<void> recargar(int alumnoId) async {
    try {
      _horario = await _service.obtenerHorario(alumnoId);
      _estado = EstadoHorario.listo;
      _error = null;
    } catch (e) {
      _error = e.toString();
      _estado = EstadoHorario.error;
    }
    notifyListeners();
  }
}