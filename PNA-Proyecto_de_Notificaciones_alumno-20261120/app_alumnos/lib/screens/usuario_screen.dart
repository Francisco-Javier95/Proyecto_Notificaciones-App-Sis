import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/historial_provider.dart';
import '../widgets/tarjeta_historial.dart';

import '../models/acceso_dia.dart';
import '../providers/auth_provider.dart';
import '../providers/usuario_provider.dart';
import '../widgets/app_footer.dart';
import '../widgets/custom_app_bar.dart';
import '../widgets/estado_badge.dart';
import '../widgets/seccion_titulo.dart';

class UsuarioScreen extends StatefulWidget {
  const UsuarioScreen({super.key});

  @override
  State<UsuarioScreen> createState() => _UsuarioScreenState();
}

class _UsuarioScreenState extends State<UsuarioScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final alumno = context.read<AuthProvider>().alumno;
      if (alumno != null) {
        context.read<UsuarioProvider>().cargarAcceso(alumno.alumnoId);
        context.read<HistorialProvider>().cargar(alumno.alumnoId);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final usuarioProv = context.watch<UsuarioProvider>();
    final alumno = auth.alumno;
    final historialProv = context.watch<HistorialProvider>();

    if (alumno == null) {
      return const Scaffold(
        body: Center(child: Text('Sesión no encontrada')),
      );
    }

    return Scaffold(
      appBar: const CustomAppBar(titulo: 'Usuario'),
      body: RefreshIndicator(
        onRefresh: () async {
          final alumno = context.read<AuthProvider>().alumno;
          if (alumno == null) return;
          await Future.wait([
            context.read<UsuarioProvider>().cargarAcceso(alumno.alumnoId),
            context.read<HistorialProvider>().recargar(alumno.alumnoId),
          ]);
        },
        child: ListView(
          padding: EdgeInsets.zero,   // ← footer pegado al borde
          children: [
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SeccionTitulo('Información y acceso del día'),

                  // ─── Tarjeta del alumno ───
                  Card(
                    elevation: 2,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              CircleAvatar(
                                radius: 28,
                                backgroundColor: Colors.indigo.shade100,
                                child: Text(
                                  _iniciales(alumno.nombreCompleto),
                                  style: const TextStyle(
                                    fontSize: 18,
                                    fontWeight: FontWeight.bold,
                                    color: Colors.indigo,
                                  ),
                                ),
                              ),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Text(
                                  alumno.nombreCompleto,
                                  style: const TextStyle(
                                    fontSize: 18,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 16),
                          _filaInfo(Icons.school_outlined, 'Carrera',
                              alumno.carrera ?? 'No registrada'),
                          const SizedBox(height: 8),
                          Row(
                            children: [
                              const Icon(Icons.verified_outlined,
                                  size: 20, color: Colors.grey),
                              const SizedBox(width: 8),
                              const Text('Estado: ',
                                  style: TextStyle(color: Colors.grey)),
                              EstadoBadge(estado: alumno.estado ?? 'Desconocido'),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),

                  // ─── Acceso del día ───
                  SeccionTitulo('Acceso del Día - ${_diaSemana()}'),
                  Card(
                    elevation: 2,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: usuarioProv.cargando
                          ? const Padding(
                              padding: EdgeInsets.symmetric(vertical: 24),
                              child: Center(child: CircularProgressIndicator()),
                            )
                          : _contenidoAcceso(usuarioProv.acceso),
                    ),
                  ),

                  // ─── Teléfono del tutor ───
                  const SeccionTitulo('Contacto'),
                  Card(
                    elevation: 2,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: ListTile(
                      leading: const Icon(Icons.phone, color: Colors.indigo),
                      title: const Text(
                          'Número telefónico del tutor registrado'),
                      subtitle: Text(
                        (alumno.telefonoTutor?.isNotEmpty ?? false)
                            ? alumno.telefonoTutor!
                            : 'No registrado',
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                    ),
                  ),

                  // ─── Historial de accesos ───
                  const SeccionTitulo('Historial de accesos'),
                  if (historialProv.cargando)
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 24),
                      child: Center(child: CircularProgressIndicator()),
                    )
                  else if (historialProv.estado == EstadoHistorial.error)
                    Card(
                      elevation: 2,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                      ),
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Text(
                          historialProv.error ?? 'No se pudo cargar el historial.',
                          style: const TextStyle(color: Colors.red),
                        ),
                      ),
                    )
                  else
                    TarjetaHistorial(accesos: historialProv.accesos),

                  if (usuarioProv.estado == EstadoAcceso.error)
                    Padding(
                      padding: const EdgeInsets.only(top: 12),
                      child: Text(
                        usuarioProv.error ??
                            'No se pudo cargar el acceso del día.',
                        style:
                            const TextStyle(color: Colors.red, fontSize: 12),
                      ),
                    ),
                ],
              ),
            ),
            const AppFooter(),   // ← NUEVO
          ],
        ),
      ),
    );
  }

  Widget _filaInfo(IconData icono, String etiqueta, String valor) {
    return Row(
      children: [
        Icon(icono, size: 20, color: Colors.grey),
        const SizedBox(width: 8),
        Text('$etiqueta: ', style: const TextStyle(color: Colors.grey)),
        Expanded(
          child: Text(
            valor,
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
        ),
      ],
    );
  }

  Widget _contenidoAcceso(AccesoDia? acceso) {
    if (acceso == null || !acceso.tieneRegistro) {
      return const Padding(
        padding: EdgeInsets.symmetric(vertical: 16),
        child: Center(
          child: Text(
            'Sin registro de acceso hoy',
            style: TextStyle(color: Colors.grey),
          ),
        ),
      );
    }

    return Column(
      children: [
        _filaAcceso(
          'Hora de entrada',
          acceso.horaEntrada ?? '—',
          acceso.estadoEntrada,
        ),
        const Divider(height: 24),
        _filaAcceso('Hora de salida', acceso.horaSalida ?? '—', null),
      ],
    );
  }

  Widget _filaAcceso(String etiqueta, String hora, String? estado) {
    Color? colorEstado;
    if (estado != null) {
      colorEstado = estado.toLowerCase() == 'puntual'
          ? Colors.green
          : Colors.orange;
    }

    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(etiqueta, style: const TextStyle(fontWeight: FontWeight.w500)),
        Row(
          children: [
            Text(
              hora,
              style: const TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            if (estado != null) ...[
              const SizedBox(width: 8),
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: colorEstado!.withOpacity(0.15),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: colorEstado),
                ),
                child: Text(
                  estado,
                  style: TextStyle(
                    color: colorEstado,
                    fontSize: 11,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ],
          ],
        ),
      ],
    );
  }

  String _iniciales(String nombreCompleto) {
    final partes = nombreCompleto
        .trim()
        .split(RegExp(r'\s+'))
        .where((p) => p.isNotEmpty)
        .toList();
    if (partes.isEmpty) return '?';
    if (partes.length == 1) return partes.first[0].toUpperCase();
    return (partes[0][0] + partes[1][0]).toUpperCase();
  }

  String _diaSemana() {
    switch (DateTime.now().weekday) {
      case DateTime.monday:
        return 'LUNES';
      case DateTime.tuesday:
        return 'MARTES';
      case DateTime.wednesday:
        return 'MIÉRCOLES';
      case DateTime.thursday:
        return 'JUEVES';
      case DateTime.friday:
        return 'VIERNES';
      default:
        return 'FIN DE SEMANA';
    }
  }
}