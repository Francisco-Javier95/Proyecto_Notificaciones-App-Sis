import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../models/dia_horario.dart';
import '../models/horario.dart';
import '../providers/auth_provider.dart';
import '../providers/horario_provider.dart';
import '../widgets/app_footer.dart';
import '../widgets/custom_app_bar.dart';

class HorarioScreen extends StatefulWidget {
  const HorarioScreen({super.key});

  @override
  State<HorarioScreen> createState() => _HorarioScreenState();
}

class _HorarioScreenState extends State<HorarioScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final alumno = context.read<AuthProvider>().alumno;
      if (alumno != null) {
        context.read<HorarioProvider>().cargar(alumno.alumnoId);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final prov = context.watch<HorarioProvider>();
    final alumno = auth.alumno;

    if (alumno == null) {
      return const Scaffold(
        body: Center(child: Text('Sesión no encontrada')),
      );
    }

    return Scaffold(
      appBar: const CustomAppBar(titulo: 'Horario'),
      body: RefreshIndicator(
        onRefresh: () =>
            context.read<HorarioProvider>().recargar(alumno.alumnoId),
        child: ListView(
          padding: EdgeInsets.zero,
          children: [
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // Título y subtítulo
                  const Text(
                    'Horario',
                    style: TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Horas de entrada a la institución',
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey.shade600,
                    ),
                  ),
                  const SizedBox(height: 20),

                  if (prov.cargando)
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 48),
                      child: Center(child: CircularProgressIndicator()),
                    )
                  else if (prov.estado == EstadoHorario.error)
                    _tarjetaError(prov.error)
                  else if (prov.horario != null)
                    _contenidoHorario(prov.horario!),
                ],
              ),
            ),
            const AppFooter(),
          ],
        ),
      ),
    );
  }

  Widget _tarjetaError(String? mensaje) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            const Icon(Icons.error_outline, color: Colors.red, size: 48),
            const SizedBox(height: 12),
            Text(
              mensaje ?? 'No se pudo cargar el horario.',
              textAlign: TextAlign.center,
              style: const TextStyle(color: Colors.red),
            ),
          ],
        ),
      ),
    );
  }

  Widget _contenidoHorario(Horario h) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // ─── Tarjeta con carrera / grado / grupo ───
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
                    const Icon(Icons.school_outlined,
                        size: 20, color: Colors.indigo),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        h.carrera ?? 'Carrera no registrada',
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Row(
                  children: [
                    _chip('Grado', '${h.grado ?? '—'}°'),
                    const SizedBox(width: 8),
                    _chip('Grupo', h.grupo ?? '—'),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),

        // ─── Tabla de horario ───
        Card(
          elevation: 2,
          clipBehavior: Clip.antiAlias,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
          child: Column(
            children: [
              _encabezadoTabla(),
              ...h.dias.map(_filaDia),
            ],
          ),
        ),
        const SizedBox(height: 16),

        // ─── NUEVO: Tarjeta de tolerancia y retardo ───
        _tarjetaToleranciaRetardo(h),
      ],
    );
  }

  Widget _chip(String etiqueta, String valor) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: Colors.indigo.shade50,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.indigo.shade200),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            '$etiqueta: ',
            style: TextStyle(
              fontSize: 12,
              color: Colors.indigo.shade700,
            ),
          ),
          Text(
            valor,
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Colors.indigo.shade900,
            ),
          ),
        ],
      ),
    );
  }

  Widget _encabezadoTabla() {
    return Container(
      color: Colors.indigo,
      padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
      child: const Row(
        children: [
          Expanded(
            flex: 3,
            child: Text(
              'Día',
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.bold,
                fontSize: 13,
              ),
            ),
          ),
          Expanded(
            flex: 2,
            child: Text(
              'Entrada',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.bold,
                fontSize: 13,
              ),
            ),
          ),
          Expanded(
            flex: 2,
            child: Text(
              'Salida',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.bold,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _filaDia(DiaHorario d) {
    return Container(
      decoration: BoxDecoration(
        border: Border(
          top: BorderSide(color: Colors.grey.shade300),
        ),
      ),
      padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
      child: Row(
        children: [
          Expanded(
            flex: 3,
            child: Text(
              d.dia,
              style: const TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          Expanded(
            flex: 2,
            child: Text(
              d.entrada ?? '—',
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 13),
            ),
          ),
          Expanded(
            flex: 2,
            child: Text(
              d.salida ?? '—',
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 13),
            ),
          ),
        ],
      ),
    );
  }

  /// Tarjeta informativa con los minutos de tolerancia y retardo
  /// definidos en el horario del alumno.
  Widget _tarjetaToleranciaRetardo(Horario h) {
    return Card(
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
                Icon(Icons.info_outline,
                    size: 20, color: Colors.indigo.shade700),
                const SizedBox(width: 8),
                const Text(
                  'Tiempos de registro',
                  style: TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),

            // Tolerancia
            _filaTiempo(
              icono: Icons.timer_outlined,
              color: Colors.green.shade700,
              etiqueta: 'Tolerancia',
              valor: '${h.toleranciaMin} min',
              descripcion:
                  'Si llegas dentro de este tiempo después de la hora de entrada, '
                  'se registra como Puntual.',
            ),
            const Divider(height: 20),

            // Retardo
            _filaTiempo(
              icono: Icons.watch_later_outlined,
              color: Colors.orange.shade800,
              etiqueta: 'Retardo',
              valor: '${h.retardoMin} min',
              descripcion:
                  'Pasada la tolerancia, este es el tiempo extra en el que aún '
                  'se permite el acceso, marcándose como Retardo.',
            ),
          ],
        ),
      ),
    );
  }

  /// Fila con ícono, etiqueta, valor y descripción.
  Widget _filaTiempo({
    required IconData icono,
    required Color color,
    required String etiqueta,
    required String valor,
    required String descripcion,
  }) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: color.withOpacity(0.12),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(icono, color: color, size: 22),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    etiqueta,
                    style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Text(
                    valor,
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: color,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 4),
              Text(
                descripcion,
                style: TextStyle(
                  fontSize: 11.5,
                  color: Colors.grey.shade600,
                  height: 1.35,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}