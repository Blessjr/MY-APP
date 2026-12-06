import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/booking_card.dart';
import '../widgets/ui.dart';

class AgentHomeScreen extends StatefulWidget {
  const AgentHomeScreen({super.key});

  @override
  State<AgentHomeScreen> createState() => _AgentHomeScreenState();
}

class _AgentHomeScreenState extends State<AgentHomeScreen> {
  Future<List<Booking>>? _future;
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
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text('${booking.reference} updated.')));
      await _refresh();
    } on ApiException catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.message)));
      }
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final session = SessionScope.of(context);
    final user = session.user!;
    final firstName = user.name.split(' ').first;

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

                final bookings = snapshot.data ?? const <Booking>[];
                final now = DateTime.now();
                final today =
                    bookings.where((b) => b.isToday && !b.isCancelled).toList()
                      ..sort(
                        (a, b) => a.scheduledFor.compareTo(b.scheduledFor),
                      );
                final upcoming =
                    bookings
                        .where(
                          (b) =>
                              b.isActive &&
                              !b.isToday &&
                              b.scheduledFor.isAfter(now),
                        )
                        .toList()
                      ..sort(
                        (a, b) => a.scheduledFor.compareTo(b.scheduledFor),
                      );
                final pending = bookings.where((b) => b.isPending).length;
                final completed = bookings.where((b) => b.isCompleted).length;

                return ListView(
                  padding: const EdgeInsets.fromLTRB(16, 20, 16, 32),
                  children: [
                    ScreenHeader(
                      eyebrow: 'Team workspace',
                      title: 'Good to see you, $firstName',
                      subtitle:
                          'Your day, appointments and workload at a glance.',
                    ),
                    if (user.isOwner) ...[
                      const SizedBox(height: 14),
                      const InfoBanner(
                        text:
                            'Owner reports and agent management live in the '
                            'web dashboard. This app shows the bookings assigned '
                            'to you.',
                      ),
                    ],
                    const SizedBox(height: 18),
                    Row(
                      children: [
                        Expanded(
                          child: _Stat(
                            label: 'TODAY',
                            value: '${today.length}',
                            color: brandNavy,
                            icon: Icons.today_outlined,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _Stat(
                            label: 'PENDING',
                            value: '$pending',
                            color: brandGoldDark,
                            icon: Icons.pending_actions_outlined,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _Stat(
                            label: 'COMPLETED',
                            value: '$completed',
                            color: const Color(0xFF17703A),
                            icon: Icons.task_alt_outlined,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 22),
                    const _SectionLabel("TODAY'S APPOINTMENTS"),
                    const SizedBox(height: 10),
                    if (today.isEmpty)
                      const EmptyState(
                        icon: Icons.free_breakfast_outlined,
                        title: 'Nothing scheduled today',
                        message:
                            'Enjoy the quiet, or check your upcoming week.',
                      )
                    else
                      for (final booking in today) ...[
                        BookingCard(
                          booking: booking,
                          currency: session.site?.currency ?? 'FCFA',
                          showActions: true,
                          showClient: true,
                          onStatus: (status) => _setStatus(booking, status),
                        ),
                        const SizedBox(height: 12),
                      ],
                    const SizedBox(height: 12),
                    const _SectionLabel('NEXT UP'),
                    const SizedBox(height: 10),
                    if (upcoming.isEmpty)
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 20,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: Theme.of(context).colorScheme.outlineVariant,
                          ),
                        ),
                        child: const Text(
                          'No upcoming appointments. New bookings will appear '
                          'here.',
                          style: TextStyle(
                            fontSize: 12.5,
                            color: Color(0xFF6B7280),
                          ),
                        ),
                      )
                    else
                      Container(
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: Theme.of(context).colorScheme.outlineVariant,
                          ),
                        ),
                        child: Column(
                          children: [
                            for (
                              var i = 0;
                              i < upcoming.length && i < 6;
                              i++
                            ) ...[
                              if (i > 0) const Divider(height: 1),
                              ListTile(
                                dense: true,
                                leading: Container(
                                  height: 40,
                                  width: 44,
                                  alignment: Alignment.center,
                                  decoration: BoxDecoration(
                                    color: brandSurface,
                                    borderRadius: BorderRadius.circular(10),
                                  ),
                                  child: Text(
                                    timeFormat.format(upcoming[i].scheduledFor),
                                    style: const TextStyle(
                                      fontSize: 11.5,
                                      fontWeight: FontWeight.w700,
                                      color: brandNavy,
                                    ),
                                  ),
                                ),
                                title: Text(
                                  upcoming[i].serviceName,
                                  style: const TextStyle(
                                    fontSize: 13.5,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                                subtitle: Text(
                                  '${dateFormat.format(upcoming[i].scheduledFor)}'
                                  ' Â· ${upcoming[i].clientName}',
                                  style: const TextStyle(fontSize: 11.5),
                                ),
                                trailing: StatusChip(booking: upcoming[i]),
                              ),
                            ],
                          ],
                        ),
                      ),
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

class _Stat extends StatelessWidget {
  const _Stat({
    required this.label,
    required this.value,
    required this.color,
    required this.icon,
  });

  final String label;
  final String value;
  final Color color;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
        boxShadow: [
          BoxShadow(
            color: brandNavy.withValues(alpha: 0.035),
            blurRadius: 16,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Flexible(
                child: Text(
                  label,
                  style: const TextStyle(
                    fontSize: 9.5,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 0.8,
                    color: brandMuted,
                  ),
                ),
              ),
              Container(
                height: 30,
                width: 30,
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.09),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Icon(icon, size: 16, color: color),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            value,
            style: TextStyle(
              fontSize: 28,
              fontWeight: FontWeight.w800,
              color: color,
              height: 1,
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel(this.text);

  final String text;

  @override
  Widget build(BuildContext context) {
    return Text(
      text,
      style: const TextStyle(
        fontSize: 11,
        fontWeight: FontWeight.w800,
        letterSpacing: 1.4,
        color: brandGoldDark,
      ),
    );
  }
}
