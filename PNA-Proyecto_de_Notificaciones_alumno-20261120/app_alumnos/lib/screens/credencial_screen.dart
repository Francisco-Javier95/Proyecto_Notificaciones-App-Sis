import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../models/credencial.dart';
import '../providers/auth_provider.dart';
import '../providers/credencial_provider.dart';
import '../widgets/app_footer.dart';
import '../widgets/custom_app_bar.dart';

class CredencialScreen extends StatefulWidget {
  const CredencialScreen({super.key});

  @override
  State<CredencialScreen> createState() => _CredencialScreenState();
}

class _CredencialScreenState extends State<CredencialScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final alumno = context.read<AuthProvider>().alumno;
      if (alumno != null) {
        context.read<CredencialProvider>().cargar(alumno.alumnoId);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final prov = context.watch<CredencialProvider>();
    final alumno = auth.alumno;

    if (alumno == null) {
      return const Scaffold(
        body: Center(child: Text('Sesión no encontrada')),
      );
    }

    return Scaffold(
      appBar: const CustomAppBar(titulo: 'Credencial'),
      body: RefreshIndicator(
        onRefresh: () =>
            context.read<CredencialProvider>().recargar(alumno.alumnoId),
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
                    'Credencial',
                    style: TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Tu identidad dentro del colegio',
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey.shade600,
                    ),
                  ),
                  const SizedBox(height: 20),

                  // Contenido según estado
                  if (prov.cargando)
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 48),
                      child: Center(child: CircularProgressIndicator()),
                    )
                  else if (prov.estado == EstadoCredencial.error)
                    _tarjetaError(prov.error)
                  else if (prov.credencial != null)
                    _tarjetaCredencial(prov.credencial!),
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
              mensaje ?? 'No se pudo cargar la credencial.',
              textAlign: TextAlign.center,
              style: const TextStyle(color: Colors.red),
            ),
          ],
        ),
      ),
    );
  }

  Widget _tarjetaCredencial(Credencial c) {
    return Card(
      elevation: 4,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // ─── Encabezado con nombre de la institución ───
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            color: Colors.indigo,
            child: Row(
              children: [
                const Icon(Icons.school, color: Colors.white, size: 22),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    c.institucion,
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      fontSize: 14,
                    ),
                  ),
                ),
              ],
            ),
          ),

          // ─── Cuerpo: foto + datos ───
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Foto centrada
                Center(child: _fotoAlumno(c)),
                const SizedBox(height: 16),

                // Nombre completo
                Center(
                  child: Text(
                    c.nombreCompleto,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                const Divider(),
                const SizedBox(height: 8),

                // Datos
                _filaDato(Icons.badge_outlined, 'Matrícula', c.matricula),
                _filaDato(Icons.school_outlined, 'Carrera', c.carrera ?? '—'),
                _filaDato(Icons.credit_card, 'CURP', c.curp),
                _filaDato(Icons.confirmation_number_outlined, 'No. Seguridad',
                    c.noSocial),
                _filaDato(Icons.warning_amber_outlined, 'Alérgico(a)',
                    c.alergia),
                _filaDato(Icons.bloodtype_outlined, 'Tipo sangre',
                    c.tipoSangre ?? '—'),
                _filaDato(Icons.phone_outlined, 'Teléfono',
                    c.telefonoTutor ?? '—'),
              ],
            ),
          ),

          // ─── Estado de la credencial (pie de la tarjeta) ───
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            color: c.credenActivo ? Colors.green.shade50 : Colors.red.shade50,
            child: Row(
              children: [
                Icon(
                  c.credenActivo
                      ? Icons.check_circle
                      : Icons.cancel,
                  color: c.credenActivo ? Colors.green.shade700 : Colors.red,
                  size: 20,
                ),
                const SizedBox(width: 8),
                Text(
                  c.credenActivo ? 'Activo' : 'Inactivo',
                  style: TextStyle(
                    color: c.credenActivo
                        ? Colors.green.shade700
                        : Colors.red,
                    fontWeight: FontWeight.bold,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _fotoAlumno(Credencial c) {
    final url = c.fotoUrlCompleta;
    if (url == null) {
      return CircleAvatar(
        radius: 56,
        backgroundColor: Colors.indigo.shade100,
        child: const Icon(Icons.person, size: 56, color: Colors.indigo),
      );
    }
    return CircleAvatar(
      radius: 56,
      backgroundColor: Colors.indigo.shade100,
      backgroundImage: NetworkImage(url),
      onBackgroundImageError: (_, __) {
        // Si falla la carga, el CircleAvatar se queda con el color de fondo.
      },
    );
  }

  Widget _filaDato(IconData icono, String etiqueta, String valor) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icono, size: 18, color: Colors.grey.shade700),
          const SizedBox(width: 10),
          SizedBox(
            width: 110,
            child: Text(
              '$etiqueta:',
              style: TextStyle(
                fontSize: 13,
                color: Colors.grey.shade600,
              ),
            ),
          ),
          Expanded(
            child: Text(
              valor,
              style: const TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }
}