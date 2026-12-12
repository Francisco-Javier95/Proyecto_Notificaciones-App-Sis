import 'package:flutter/foundation.dart';
import '../models/acceso_dia.dart';
import '../services/acceso_service.dart';

enum EstadoAcceso { inicial, cargando, listo, error }

/// Provider que maneja el estado de la pantalla de Usuario
/// (acceso del día, carga, errores).
class UsuarioProvider extends ChangeNotifier {
  final AccesoService _accesoService;

  UsuarioProvider({AccesoService? accesoService})
      : _accesoService = accesoService ?? AccesoService();

  EstadoAcceso _estado = EstadoAcceso.inicial;
  AccesoDia? _acceso;
  String? _error;

  EstadoAcceso get estado => _estado;
  AccesoDia? get acceso => _acceso;
  String? get error => _error;
  bool get cargando => _estado == EstadoAcceso.cargando;

  Future<void> cargarAcceso(int alumnoId) async {
    _estado = EstadoAcceso.cargando;
    _error = null;
    notifyListeners();

    try {
      _acceso = await _accesoService.obtenerAccesoHoy(alumnoId);
      _estado = EstadoAcceso.listo;
    } catch (e) {
      _error = e.toString();
      _acceso = AccesoDia(); // vacío para no romper la UI
      _estado = EstadoAcceso.error;
    }
    notifyListeners();
  }
}