import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:material_ui/material_ui.dart';
import 'package:noventiq_mobile/app.dart';
import 'package:noventiq_mobile/core/api_client.dart';
import 'package:noventiq_mobile/core/session.dart';
import 'package:noventiq_mobile/models/models.dart';
import 'package:noventiq_mobile/screens/contact_screen.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('signed-out users see the public home', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final client = MockClient((request) async {
      if (request.url.path.endsWith('/site/')) {
        return http.Response(jsonEncode(_siteResponse), 200);
      }
      if (request.url.path.endsWith('/services/')) {
        return http.Response(jsonEncode({'results': []}), 200);
      }
      return http.Response('{}', 404);
    });
    final session = Session(
      api: ApiClient(baseUrl: 'http://127.0.0.1:8000/api', client: client),
      prefs: prefs,
    )..ready = true;
    await session.refreshSite();

    await tester.pumpWidget(NoventiqApp(session: session));
    await tester.pumpAndSettle();

    expect(find.text('Start a project'), findsOneWidget);
    expect(find.text('No services published yet'), findsOneWidget);
  });

  testWidgets('contact form submits the enquiry to Django', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    Map<String, dynamic>? submittedEnquiry;
    final client = MockClient((request) async {
      if (request.url.path.endsWith('/enquiries/')) {
        submittedEnquiry = jsonDecode(request.body) as Map<String, dynamic>;
        return http.Response('{}', 201);
      }
      return http.Response('{}', 404);
    });
    final session = Session(
      api: ApiClient(baseUrl: 'http://127.0.0.1:8000/api', client: client),
      prefs: prefs,
    )..site = PublicSite.fromJson(_siteResponse);

    await tester.pumpWidget(
      SessionScope(
        session: session,
        child: MaterialApp(home: ContactScreen(source: 'contact')),
      ),
    );
    await tester.pumpAndSettle();

    final fields = find.byType(TextFormField);
    final contactScroll = find.byType(Scrollable).first;
    await tester.scrollUntilVisible(
      fields.at(0),
      300,
      scrollable: contactScroll,
    );
    await tester.enterText(fields.at(0), 'Alex Example');
    await tester.scrollUntilVisible(
      fields.at(1),
      300,
      scrollable: contactScroll,
    );
    await tester.enterText(fields.at(1), 'alex@example.com');
    await tester.scrollUntilVisible(
      fields.at(4),
      300,
      scrollable: contactScroll,
    );
    await tester.enterText(fields.at(4), 'I would like to discuss a project.');
    await tester.scrollUntilVisible(
      find.text('Send message'),
      300,
      scrollable: contactScroll,
    );
    await tester.tap(find.text('Send message'));
    await tester.pumpAndSettle();

    expect(submittedEnquiry?['name'], 'Alex Example');
    expect(submittedEnquiry?['source'], 'contact');
    expect(
      find.text(
        "Thanks — your message was received. We'll be in touch shortly.",
      ),
      findsOneWidget,
    );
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
        'is_featured': true,
        'price_from': '15000.00',
      });

      expect(service.id, 3);
      expect(service.title, 'Digital printing');
      expect(service.durationMinutes, 60);
      expect(service.agentCount, 2);
      expect(service.isFeatured, isTrue);
      expect(service.priceFrom, 15000.0);
      expect(service.image, isNull);
    });
  });

  test('PublicSite rejects invalid brand colors', () {
    expect(
      () => PublicSite.fromJson({..._siteResponse, 'primary_color': 'navy'}),
      throwsFormatException,
    );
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

const _siteResponse = {
  'business_name': 'NOVENTIQ Technologies',
  'tagline': 'Smart growth through technology',
  'short_description': 'Digital solutions for growing businesses.',
  'motto': 'Innovation. Precision. Excellence.',
  'pillars': [],
  'hero_image': '',
  'primary_color': '#0A1F44',
  'accent_color': '#C8963E',
  'surface_color': '#F7F4EE',
  'text_color': '#0F1420',
  'currency': 'FCFA',
  'opening_hours': '',
  'social_links': [],
  'contacts': [],
  'locations': [],
  'highlights': [],
  'service_count': 0,
  'agent_count': 0,
};
