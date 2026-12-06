import 'package:material_ui/material_ui.dart';

import 'core/session.dart';
import 'core/theme.dart';
import 'screens/home_shell.dart';
import 'screens/public_shell.dart';
import 'widgets/ui.dart';

/// Makes [Session] reachable from any widget and rebuilds dependants on change.
class SessionScope extends InheritedNotifier<Session> {
  const SessionScope({
    super.key,
    required Session session,
    required super.child,
  }) : super(notifier: session);

  static Session of(BuildContext context) {
    final scope = context.dependOnInheritedWidgetOfExactType<SessionScope>();
    assert(scope != null, 'SessionScope is missing above this widget.');
    return scope!.notifier!;
  }
}

class NoventiqApp extends StatelessWidget {
  const NoventiqApp({super.key, required this.session});

  final Session session;

  @override
  Widget build(BuildContext context) {
    return SessionScope(
      session: session,
      child: AnimatedBuilder(
        animation: session,
        builder: (context, _) => MaterialApp(
          title: session.site?.businessName ?? 'NOVENTIQ Technologies',
          debugShowCheckedModeBanner: false,
          theme: buildAppTheme(site: session.site),
          home: const _Root(),
        ),
      ),
    );
  }
}

class _Root extends StatelessWidget {
  const _Root();

  @override
  Widget build(BuildContext context) {
    final session = SessionScope.of(context);
    if (!session.ready) return const _Splash();
    if (!session.isSignedIn) return const PublicShell();
    return const HomeShell();
  }
}

class _Splash extends StatelessWidget {
  const _Splash();

  @override
  Widget build(BuildContext context) {
    return const Scaffold(
      backgroundColor: brandNavy,
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            BrandMark(size: 64, light: true),
            SizedBox(height: 18),
            Text(
              'NOVENTIQ',
              style: TextStyle(
                color: Colors.white,
                fontSize: 22,
                fontWeight: FontWeight.w800,
                letterSpacing: 2,
              ),
            ),
            SizedBox(height: 6),
            Text(
              'Innovation. Precision. Excellence.',
              style: TextStyle(color: Colors.white70, fontSize: 12),
            ),
            SizedBox(height: 28),
            SizedBox(
              height: 22,
              width: 22,
              child: CircularProgressIndicator(
                strokeWidth: 2.4,
                color: brandGold,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
