import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'core/api_client.dart';
import 'core/session.dart';

/// Override at build time:
///   flutter run --dart-define=API_BASE=http://10.0.2.2:8000/api
const apiBase = String.fromEnvironment(
  'API_BASE',
  defaultValue: 'http://127.0.0.1:8000/api',
);

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final prefs = await SharedPreferences.getInstance();
  final session = Session(
    api: ApiClient(baseUrl: apiBase),
    prefs: prefs,
  );
  await session.restore();

  runApp(NoventiqApp(session: session));
}
