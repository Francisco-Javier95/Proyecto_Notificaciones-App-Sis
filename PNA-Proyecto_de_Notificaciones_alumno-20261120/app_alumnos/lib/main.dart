import 'package:app_alumnos/providers/historial_provider.dart';
import 'package:flutter/material.dart';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:provider/provider.dart';

import 'providers/auth_provider.dart';
import 'providers/usuario_provider.dart';
import 'providers/credencial_provider.dart';
import 'providers/horario_provider.dart';

import 'screens/login_screen.dart';
import 'screens/usuario_screen.dart';
import 'screens/credencial_screen.dart';
import 'screens/horario_screen.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await dotenv.load(fileName: '.env');
  runApp(const AppAlumnos());
}

class AppAlumnos extends StatelessWidget {
  const AppAlumnos({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        ChangeNotifierProvider(create: (_) => UsuarioProvider()),
        ChangeNotifierProvider(create: (_) => CredencialProvider()),
        ChangeNotifierProvider(create: (_) => HorarioProvider()),
        ChangeNotifierProvider(create: (_) => HistorialProvider()),
      ],
      child: MaterialApp(
        title: 'Check Class',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          useMaterial3: true,
          colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
          appBarTheme: const AppBarTheme(
            backgroundColor: Colors.indigo,
            foregroundColor: Colors.white,
          ),
        ),
        initialRoute: '/login',
        routes: {
          '/login': (_) => const LoginScreen(),
          '/usuario': (_) => const UsuarioScreen(),
          '/credencial': (_) => const CredencialScreen(),
          '/horario': (_) => const HorarioScreen(),
        },
      ),
    );
  }
}