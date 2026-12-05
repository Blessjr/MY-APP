import 'package:flutter_test/flutter_test.dart';
import 'package:noventiq_mobile/app.dart';
import 'package:noventiq_mobile/core/api_client.dart';
import 'package:noventiq_mobile/core/session.dart';
import 'package:noventiq_mobile/models/models.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('signed-out users see the sign-in screen', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final session = Session(
      api: ApiClient(baseUrl: 'http://127.0.0.1:8000/api'),
      prefs: prefs,
    )..ready = true;

    await tester.pumpWidget(NoventiqApp(session: session));
    await tester.pump();

    expect(find.text('Welcome back'), findsOneWidget);
    expect(find.text('Sign in'), findsOneWidget);
  });

  group('resultsOf', () {
    test('reads a paginated DRF response', () {
      final rows = resultsOf({
        'count': 1,
        'results': [
          {'id': 7, 'title': 'Brand design'},
        ],
      });
      expect(rows, hasLength(1));
      expect(rows.first['id'], 7);
    });

    test('reads a plain list response', () {
      final rows = resultsOf([
        {'id': 1},
        {'id': 2},
      ]);
      expect(rows, hasLength(2));
    });
  });

  group('Service.fromJson', () {
    test('parses numbers and defaults', () {
      final service = Service.fromJson({
        'id': 3,
        'title': 'Digital printing',
        'slug': 'digital-printing',
        'summary': 'Fast, sharp prints.',
        'description': '',
        'icon': 'image',
        'duration_minutes': 60,
        'agent_count': 2,
        'price_from': '15000.00',
      });

      expect(service.id, 3);
      expect(service.title, 'Digital printing');
      expect(service.durationMinutes, 60);
      expect(service.agentCount, 2);
      expect(service.priceFrom, 15000.0);
      expect(service.image, isNull);
    });
  });

  group('Booking.fromJson', () {
    test('exposes status helpers', () {
      final booking = Booking.fromJson({
        'reference': 'NVQ-ABC12345',
        'service_name': 'Brand design',
        'agent_name': 'Amina',
        'client_name': 'Kofi',
        'scheduled_for': '2026-12-10T09:00:00+01:00',
        'duration_minutes': 60,
        'status': 'pending',
        'status_label': 'Pending',
        'notes': '',
        'can_cancel': true,
        'price': 25000,
      });

      expect(booking.reference, 'NVQ-ABC12345');
      expect(booking.isPending, isTrue);
      expect(booking.isActive, isTrue);
      expect(booking.canCancel, isTrue);
      expect(booking.price, 25000.0);
    });
  });
}
