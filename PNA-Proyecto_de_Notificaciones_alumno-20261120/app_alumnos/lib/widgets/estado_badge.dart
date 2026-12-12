import 'package:flutter/material.dart';

/// Badge de color según el estado del alumno.
class EstadoBadge extends StatelessWidget {
  final String estado; // "Activo" | "Suspendido" | "Baja"

  const EstadoBadge({super.key, required this.estado});

  Color get _color {
    switch (estado.toLowerCase()) {
      case 'activo':
        return Colors.green;
      case 'suspendido':
        return Colors.amber.shade700;
      case 'baja':
        return Colors.red;
      default:
        return Colors.grey;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
      decoration: BoxDecoration(
        color: _color.withOpacity(0.15),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: _color),
      ),
      child: Text(
        estado,
        style: TextStyle(
          color: _color,
          fontWeight: FontWeight.w600,
          fontSize: 12,
        ),
      ),
    );
  }
}