import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';

/// AppBar personalizada con:
/// - Izquierda: menú hamburguesa (PopupMenu desplegable hacia abajo)
/// - Derecha: avatar con iniciales que abre PopupMenu (nombre + cerrar sesión)
class CustomAppBar extends StatelessWidget implements PreferredSizeWidget {
  final String titulo;

  const CustomAppBar({
    super.key,
    required this.titulo,
  });

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    final alumno = context.watch<AuthProvider>().alumno;
    final iniciales = _iniciales(alumno?.nombreCompleto ?? '?');
    final nombreSinApellidos = _nombreSinApellidos(alumno?.nombreCompleto ?? '');

    return AppBar(
      title: Text(titulo),

      // ─── Menú hamburguesa (desplegable hacia abajo) ───
      leading: PopupMenuButton<String>(
        tooltip: 'Menú',
        offset: const Offset(0, 48), // lo posiciona debajo del ícono
        icon: const Icon(Icons.menu),
        onSelected: (ruta) {
          if (ruta == '/usuario' ||
              ruta == '/credencial' ||
              ruta == '/horario') {
            Navigator.of(context).pushReplacementNamed(ruta);
          }
        },
        itemBuilder: (context) => [
          _itemMenu(context, 'Usuario', Icons.person, '/usuario'),
          _itemMenu(context, 'Credencial', Icons.badge, '/credencial'),
          _itemMenu(context, 'Horario', Icons.schedule, '/horario'),
        ],
      ),

      actions: [
        // ─── Avatar con iniciales → menú de cuenta ───
        PopupMenuButton<String>(
          tooltip: 'Cuenta',
          offset: const Offset(0, 48),
          icon: CircleAvatar(
            radius: 18,
            backgroundColor: Colors.white,
            child: Text(
              iniciales,
              style: const TextStyle(
                color: Colors.indigo,
                fontWeight: FontWeight.bold,
                fontSize: 13,
              ),
            ),
          ),
          onSelected: (value) async {
            if (value == 'logout') {
              final auth = context.read<AuthProvider>();
              await auth.logout();
              if (context.mounted) {
                Navigator.of(context).pushNamedAndRemoveUntil(
                  '/login',
                  (route) => false,
                );
              }
            }
          },
          itemBuilder: (context) => [
            PopupMenuItem<String>(
              enabled: false,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    nombreSinApellidos.isEmpty ? 'Alumno' : nombreSinApellidos,
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      color: Colors.black87,
                    ),
                  ),
                  const SizedBox(height: 4),
                  const Divider(height: 1),
                ],
              ),
            ),
            const PopupMenuItem<String>(
              value: 'logout',
              child: Row(
                children: [
                  Icon(Icons.logout, size: 20, color: Colors.red),
                  SizedBox(width: 8),
                  Text('Cerrar sesión'),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(width: 8),
      ],
    );
  }

  /// Item del menú hamburguesa con ícono + texto.
  PopupMenuItem<String> _itemMenu(
      BuildContext context, String titulo, IconData icono, String ruta) {
    // Resaltamos la sección actual comparando con el título del AppBar
    final activo = this.titulo == titulo;
    return PopupMenuItem<String>(
      value: ruta,
      child: Row(
        children: [
          Icon(icono, size: 20, color: activo ? Colors.indigo : null),
          const SizedBox(width: 12),
          Text(
            titulo,
            style: TextStyle(
              fontWeight: activo ? FontWeight.bold : FontWeight.normal,
              color: activo ? Colors.indigo : null,
            ),
          ),
        ],
      ),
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

  String _nombreSinApellidos(String nombreCompleto) {
    final partes = nombreCompleto.trim().split(RegExp(r'\s+'));
    return partes.isNotEmpty ? partes.first : '';
  }
}