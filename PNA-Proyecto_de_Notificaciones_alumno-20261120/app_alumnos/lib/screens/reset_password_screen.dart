import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../utils/validators.dart';
import '../widgets/custom_text_field.dart';
import '../widgets/primary_button.dart';

/// Pantalla para restablecer la contraseña del alumno.
class ResetPasswordScreen extends StatefulWidget {
  const ResetPasswordScreen({super.key});

  @override
  State<ResetPasswordScreen> createState() => _ResetPasswordScreenState();
}

class _ResetPasswordScreenState extends State<ResetPasswordScreen> {
  final _formKey = GlobalKey<FormState>();
  final _correoCtrl = TextEditingController();
  final _curpCtrl = TextEditingController();
  final _matriculaCtrl = TextEditingController();
  final _nuevaCtrl = TextEditingController();
  final _confirmarCtrl = TextEditingController();

  @override
  void dispose() {
    _correoCtrl.dispose();
    _curpCtrl.dispose();
    _matriculaCtrl.dispose();
    _nuevaCtrl.dispose();
    _confirmarCtrl.dispose();
    super.dispose();
  }

  Future<void> _onRestablecer() async {
    if (!_formKey.currentState!.validate()) return;

    if (_nuevaCtrl.text != _confirmarCtrl.text) {
      _mostrarSnack('Las contraseñas no coinciden', esError: true);
      return;
    }

    final auth = context.read<AuthProvider>();
    final ok = await auth.restablecerPassword(
      correo: _correoCtrl.text,
      curp: _curpCtrl.text,
      matricula: _matriculaCtrl.text,
      nuevaPassword: _nuevaCtrl.text,
      confirmarPassword: _confirmarCtrl.text,
    );

    if (!mounted) return;

    if (ok) {
      _mostrarSnack('Contraseña restablecida correctamente', esError: false);
      _limpiarFormulario();
      // Regresa al login tras 1.2 s
      await Future.delayed(const Duration(milliseconds: 1200));
      if (mounted) Navigator.of(context).pop();
    } else {
      _mostrarSnack(auth.error ?? 'No se pudo restablecer', esError: true);
    }
  }

  void _mostrarSnack(String mensaje, {required bool esError}) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(mensaje),
        backgroundColor: esError ? Colors.redAccent : Colors.green,
      ),
    );
  }

  void _limpiarFormulario() {
    _correoCtrl.clear();
    _curpCtrl.clear();
    _matriculaCtrl.clear();
    _nuevaCtrl.clear();
    _confirmarCtrl.clear();
    _formKey.currentState?.reset();
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();

    return Scaffold(
      appBar: AppBar(title: const Text('Restablecer contraseña')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 24),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Icon(Icons.lock_reset, size: 64, color: Colors.indigo),
                const SizedBox(height: 12),
                const Text(
                  'Ingresa tus datos para restablecer tu contraseña',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: Colors.grey),
                ),
                const SizedBox(height: 24),

                CustomTextField(
                  controller: _correoCtrl,
                  label: 'Usuario (correo electrónico)',
                  prefixIcon: Icons.email_outlined,
                  keyboardType: TextInputType.emailAddress,
                  validator: Validators.email,
                ),
                const SizedBox(height: 14),

                CustomTextField(
                  controller: _curpCtrl,
                  label: 'CURP',
                  hint: '18 caracteres',
                  prefixIcon: Icons.badge_outlined,
                  textCapitalization: TextCapitalization.characters,
                  validator: Validators.curp,
                ),
                const SizedBox(height: 14),

                CustomTextField(
                  controller: _matriculaCtrl,
                  label: 'Matrícula',
                  prefixIcon: Icons.numbers,
                  validator: Validators.matricula,
                ),
                const SizedBox(height: 14),

                CustomTextField(
                  controller: _nuevaCtrl,
                  label: 'Nueva contraseña',
                  prefixIcon: Icons.lock_outline,
                  obscure: true,
                  validator: Validators.password,
                ),
                const SizedBox(height: 14),

                CustomTextField(
                  controller: _confirmarCtrl,
                  label: 'Confirmar contraseña',
                  prefixIcon: Icons.lock_outline,
                  obscure: true,
                  validator: (v) {
                    if (v == null || v.isEmpty) {
                      return 'Confirma tu contraseña';
                    }
                    if (v != _nuevaCtrl.text) {
                      return 'Las contraseñas no coinciden';
                    }
                    return null;
                  },
                ),
                const SizedBox(height: 28),

                PrimaryButton(
                  texto: 'Restablecer contraseña',
                  cargando: auth.cargando,
                  onPressed: _onRestablecer,
                ),
                const SizedBox(height: 12),

                TextButton(
                  onPressed: () => Navigator.of(context).pop(),
                  child: const Text('Volver a iniciar sesión'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}