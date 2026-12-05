import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class ActivityScreen extends StatefulWidget {
  const ActivityScreen({super.key});

  @override
  State<ActivityScreen> createState() => _ActivityScreenState();
}

class _ActivityScreenState extends State<ActivityScreen> {
  Future<List<Activity>>? _future;
  bool _working = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _future ??= _load();
  }

  Future<List<Activity>> _load() async {
    final data = await SessionScope.of(context).api.get('/agent/activities/');
    return resultsOf(data).map(Activity.fromJson).toList();
  }

  Future<void> _refresh() async {
    setState(() => _future = _load());
    await _future;
  }

  Future<void> _addNote() async {
    final controller = TextEditingController();
    final text = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Add a note'),
        content: TextField(
          controller: controller,
          autofocus: true,
          maxLines: 3,
          maxLength: 255,
          decoration: const InputDecoration(
            hintText: 'Client call, follow-up, reminderâ€¦',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(context).pop(controller.text.trim()),
            child: const Text('Save note'),
          ),
        ],
      ),
    );
    controller.dispose();
    if (text == null || text.isEmpty) return;
    if (!mounted) return;

    setState(() => _working = true);
    try {
      await SessionScope.of(context)
          .api
          .post('/agent/activities/', body: {'message': text});
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Note saved.')),
      );
      await _refresh();
    } on ApiException catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(error.message)),
        );
      }
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  IconData _iconFor(String kind) {
    switch (kind) {
      case 'booking_created':
        return Icons.event_available_outlined;
      case 'status_changed':
        return Icons.sync_alt;
      case 'schedule_updated':
        return Icons.calendar_month_outlined;
      case 'time_off_added':
        return Icons.beach_access_outlined;
      default:
        return Icons.sticky_note_2_outlined;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (_working) const LinearProgressIndicator(minHeight: 2),
        Expanded(
          child: RefreshIndicator(
            onRefresh: _refresh,
            child: FutureBuilder<List<Activity>>(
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
                        message:
                            error is ApiException ? error.message : '$error',
                        onRetry: _refresh,
                      ),
                    ],
                  );
                }

                final activities = snapshot.data ?? const <Activity>[];

                return ListView(
                  padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
                  children: [
                    ScreenHeader(
                      title: 'Activity log',
                      subtitle:
                          'A private record of bookings, schedule changes and notes.',
                      action: IconButton.filledTonal(
                        tooltip: 'Add note',
                        onPressed: _working ? null : _addNote,
                        icon: const Icon(Icons.add),
                      ),
                    ),
                    const SizedBox(height: 18),
                    if (activities.isEmpty)
                      EmptyState(
                        icon: Icons.history,
                        title: 'No activity yet',
                        message:
                            'Bookings and schedule changes appear here. Add a '
                            'note to keep a personal log.',
                        action: FilledButton.icon(
                          onPressed: _working ? null : _addNote,
                          icon: const Icon(Icons.add, size: 18),
                          label: const Text('Add a note'),
                        ),
                      )
                    else
                      Container(
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(18),
                          border: Border.all(
                            color:
                                Theme.of(context).colorScheme.outlineVariant,
                          ),
                        ),
                        child: Column(
                          children: [
                            for (var i = 0; i < activities.length; i++) ...[
                              if (i > 0) const Divider(height: 1),
                              ListTile(
                                leading: Container(
                                  height: 38,
                                  width: 38,
                                  decoration: BoxDecoration(
                                    color: brandNavy.withValues(alpha: 0.06),
                                    borderRadius: BorderRadius.circular(11),
                                  ),
                                  child: Icon(
                                    _iconFor(activities[i].kind),
                                    size: 18,
                                    color: brandNavy,
                                  ),
                                ),
                                title: Text(
                                  activities[i].message,
                                  style: const TextStyle(
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600,
                                    height: 1.35,
                                  ),
                                ),
                                subtitle: Padding(
                                  padding: const EdgeInsets.only(top: 3),
                                  child: Text(
                                    '${activities[i].kindLabel} Â· '
                                    '${dateTimeFormat.format(activities[i].createdAt)}',
                                    style: const TextStyle(
                                      fontSize: 11.5,
                                      color: Color(0xFF6B7280),
                                    ),
                                  ),
                                ),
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
