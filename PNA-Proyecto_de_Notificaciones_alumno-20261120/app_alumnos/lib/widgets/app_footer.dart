import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

/// Footer reutilizable con:
/// - Izquierda: copyright
/// - Derecha: ícono + "Contacto" → abre WhatsApp
class AppFooter extends StatelessWidget {
  const AppFooter({super.key});

  // Número de atención a dudas (formato internacional sin '+' ni guiones para wa.me)
  static const String _telefonoWhatsApp = '522471242745';
  static const String _telefonoVisible = '+52 247-124-2745';

  Future<void> _abrirWhatsApp(BuildContext context) async {
    // Mensaje prellenado (opcional, puedes cambiarlo o quitarlo)
    final mensaje = Uri.encodeComponent(
      'Hola, tengo una duda sobre la aplicación de alumnos.',
    );
    final uri = Uri.parse('https://wa.me/$_telefonoWhatsApp?text=$mensaje');

    try {
      final ok = await launchUrl(uri, mode: LaunchMode.externalApplication);
      if (!ok && context.mounted) {
        _mostrarError(context, 'No se pudo abrir WhatsApp.');
      }
    } catch (_) {
      if (context.mounted) {
        _mostrarError(context, 'No se pudo abrir WhatsApp.');
      }
    }
  }

  void _mostrarError(BuildContext context, String mensaje) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(mensaje), backgroundColor: Colors.redAccent),
    );
  }

  @override
  Widget build(BuildContext context) {
    final textoGris = TextStyle(
      fontSize: 11,
      color: Colors.grey.shade600,
      height: 1.3,
    );

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        border: Border(top: BorderSide(color: Colors.grey.shade300)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          // ─── Copyright (izquierda) ───
          Expanded(
            child: Text(
              '2026 © Sistema de notificaciones\n'
              'Todos los derechos reservados',
              style: textoGris,
            ),
          ),
          const SizedBox(width: 12),

          // ─── Contacto WhatsApp (derecha) ───
          InkWell(
            onTap: () => _abrirWhatsApp(context),
            borderRadius: BorderRadius.circular(8),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.phone, size: 18, color: Colors.green.shade700),
                  const SizedBox(width: 6),
                  Text(
                    'Contacto',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w600,
                      color: Colors.green.shade700,
                      decoration: TextDecoration.underline,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}