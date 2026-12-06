import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/booking_card.dart';
import '../widgets/ui.dart';

class BookingsScreen extends StatefulWidget {
  const BookingsScreen({super.key, this.staffView = false});

  final bool staffView;

  @override
  State<BookingsScreen> createState() => _BookingsScreenState();
}

class _BookingsScreenState extends State<BookingsScreen> {
  Future<List<Booking>>? _future;
  String _filter = 'all';
  bool _working = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _future ??= _load();
  }

  Future<List<Booking>> _load() async {
    final data = await SessionScope.of(context).api.get('/bookings/');
    return resultsOf(data).map(Booking.fromJson).toList();
  }

  Future<void> _refresh() async {
    setState(() => _future = _load());
    await _future;
  }

  Future<void> _setStatus(Booking booking, String status) async {
    setState(() => _working = true);
    try {
      await SessionScope.of(context).api.post(
        '/bookings/${booking.reference}/status/',
        body: {'status': status},
      );
      if (!mounted) return;
      _snack('${booking.reference} updated.');
      await _refresh();
    } on ApiException catch (error) {
      if (mounted) _snack(error.message);
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  Future<void> _cancel(Booking booking) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Cancel booking?'),
        content: Text(
          '${booking.serviceName} on '
          '${dateTimeFormat.format(booking.scheduledFor)} will be cancelled.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Keep it'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Cancel booking'),
          ),
        ],
      ),
    );
    if (confirmed != true || !mounted) return;

    setState(() => _working = true);
    try {
      await SessionScope.of(context).api
          .post('/bookings/${booking.reference}/cancel/');
      if (!mounted) return;
      _snack('${booking.reference} cancelled.');
      await _refresh();
    } on ApiException catch (error) {
      if (mounted) _snack(error.message);
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  void _snack(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (_working) const LinearProgressIndicator(minHeight: 2),
        Expanded(
          child: RefreshIndicator(
            onRefresh: _refresh,
            child: FutureBuilder<List<Booking>>(
              future: _future,
              builder: (context, snapshot) {
                if (snapshot.connectionState == ConnectionState.waiting) {
                  return const Center(child: CircularProgressIndicator());
                }
                if (snapshot.hasError) {
                  final error = snapshot.error;
                  return ListView(
                    padding: const EdgeInsets.all(16),
                    children: [
                      ErrorView(
                        message: error is ApiException
                            ? error.message
                            : '$error',
                        onRetry: _refresh,
                      ),
                    ],
                  );
                }

                final all = snapshot.data ?? const <Booking>[];
                final visible = _filter == 'all'
                    ? all
                    : all.where((b) => b.status == _filter).toList();

                return ListView(
                  padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
                  children: [
                    ScreenHeader(
                      eyebrow: widget.staffView
                          ? 'Team workspace'
                          : 'Your account',
                      title: widget.staffView ? 'Bookings' : 'My bookings',
                      subtitle: widget.staffView
                          ? 'Confirm, complete or cancel appointments.'
                          : 'Track every request from pending to completed.',
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      height: 38,
                      child: ListView(
                        scrollDirection: Axis.horizontal,
                        children: [
                          for (final entry in const [
                            ('all', 'All'),
                            ('pending', 'Pending'),
                            ('confirmed', 'Confirmed'),
                            ('completed', 'Completed'),
                            ('cancelled', 'Cancelled'),
                          ])
                            Padding(
                              padding: const EdgeInsets.only(right: 8),
                              child: ChoiceChip(
                                label: Text(entry.$2),
                                selected: _filter == entry.$1,
                                onSelected: (_) =>
                                    setState(() => _filter = entry.$1),
                                selectedColor: brandNavy,
                                backgroundColor: Colors.white,
                                side: BorderSide(
                                  color: _filter == entry.$1
                                      ? brandNavy
                                      : Theme.of(context)
                                            .colorScheme
                                            .outlineVariant,
                                ),
                                labelStyle: TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                  color: _filter == entry.$1
                                      ? Colors.white
                                      : brandInk,
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 14),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 11,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.72),
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: Row(
                        children: [
                          const Icon(
                            Icons.event_available_outlined,
                            size: 17,
                            color: brandGoldDark,
                          ),
                          const SizedBox(width: 8),
                          Text(
                            '${visible.length} '
                            '${visible.length == 1 ? 'appointment' : 'appointments'}',
                            style: const TextStyle(
                              color: brandMuted,
                              fontSize: 12.5,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 12),
                    if (visible.isEmpty)
                      EmptyState(
                        icon: Icons.event_note_outlined,
                        title: widget.staffView
                            ? 'No bookings match this filter'
                            : 'No bookings yet',
                        message: widget.staffView
                            ? 'Try a different status.'
                            : 'Your booked services will appear here.',
                      )
                    else
                      for (final booking in visible) ...[
                        BookingCard(
                          booking: booking,
                          currency:
                              SessionScope.of(context).site?.currency ?? 'FCFA',
                          showActions: widget.staffView,
                          showClient: widget.staffView,
                          onStatus: widget.staffView
                              ? (status) => _setStatus(booking, status)
                              : null,
                          onCancel: widget.staffView
                              ? null
                              : () => _cancel(booking),
                        ),
                        const SizedBox(height: 12),
                      ],
                  ],
                );
              },
            ),
          ),
        ),
      ],
    );
  }
}
