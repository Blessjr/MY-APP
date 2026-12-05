import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class _ScheduleData {
  const _ScheduleData(this.windows, this.timeOff);

  final List<Availability> windows;
  final List<TimeOff> timeOff;
}

class _WindowInput {
  const _WindowInput(this.weekday, this.start, this.end);

  final int weekday;
  final TimeOfDay start;
  final TimeOfDay end;
}

class _TimeOffInput {
  const _TimeOffInput(this.start, this.end, this.reason);

  final DateTime start;
  final DateTime end;
  final String reason;
}

class ScheduleScreen extends StatefulWidget {
  const ScheduleScreen({super.key});

  @override
  State<ScheduleScreen> createState() => _ScheduleScreenState();
}

class _ScheduleScreenState extends State<ScheduleScreen> {
  Future<_ScheduleData>? _future;
  bool _working = false;

  static const _weekdays = [
    'Monday',
    'Tuesday',
    'Wednesday',
    'Thursday',
    'Friday',
    'Saturday',
    'Sunday',
  ];

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _future ??= _load();
  }

  Future<_ScheduleData> _load() async {
    final api = SessionScope.of(context).api;
    final results = await Future.wait([
      api.get('/agent/schedule/'),
      api.get('/agent/time-off/'),
    ]);
    return _ScheduleData(
      resultsOf(results[0]).map(Availability.fromJson).toList(),
      resultsOf(results[1]).map(TimeOff.fromJson).toList(),
    );
  }

  Future<void> _refresh() async {
    setState(() => _future = _load());
    await _future;
  }

  String _timeParam(TimeOfDay time) {
    final hour = time.hour.toString().padLeft(2, '0');
    final minute = time.minute.toString().padLeft(2, '0');
    return '$hour:$minute:00';
  }

  String _dateParam(DateTime date) {
    final month = date.month.toString().padLeft(2, '0');
    final day = date.day.toString().padLeft(2, '0');
    return '${date.year}-$month-$day';
  }

  void _snack(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  Future<T?> _guard<T>(Future<T?> Function() action) async {
    setState(() => _working = true);
    try {
      return await action();
    } on ApiException catch (error) {
      if (mounted) _snack(error.message);
      return null;
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  Future<void> _addWindow() async {
    final input = await showDialog<_WindowInput>(
      context: context,
      builder: (_) => const _WindowDialog(weekdays: _weekdays),
    );
    if (input == null) return;

    final end = input.end.hour * 60 + input.end.minute;
    final start = input.start.hour * 60 + input.start.minute;
    if (end <= start) {
      _snack('End time must be after the start time.');
      return;
    }

    final ok = await _guard(() async {
      await SessionScope.of(context).api.post('/agent/schedule/', body: {
        'weekday': input.weekday,
        'start_time': _timeParam(input.start),
        'end_time': _timeParam(input.end),
        'is_active': true,
      });
      return true;
    });
    if (ok == true) {
      if (!mounted) return;
      _snack('Working hours added.');
      await _refresh();
    }
  }

  Future<void> _toggle(Availability window) async {
    final ok = await _guard(() async {
      await SessionScope.of(context)
          .api
          .patch('/agent/schedule/${window.id}/', body: {
        'is_active': !window.isActive,
      });
      return true;
    });
    if (ok == true) {
      if (!mounted) return;
      await _refresh();
    }
  }

  Future<void> _deleteWindow(Availability window) async {
    final ok = await _guard(() async {
      await SessionScope.of(context)
          .api
          .delete('/agent/schedule/${window.id}/');
      return true;
    });
    if (ok == true) {
      if (!mounted) return;
      _snack('Working hours removed.');
      await _refresh();
    }
  }

  Future<void> _addTimeOff() async {
    final input = await showDialog<_TimeOffInput>(
      context: context,
      builder: (_) => const _TimeOffDialog(),
    );
    if (input == null) return;
    if (input.end.isBefore(input.start)) {
      _snack('End date must be on or after the start date.');
      return;
    }

    final ok = await _guard(() async {
      await SessionScope.of(context).api.post('/agent/time-off/', body: {
        'start_date': _dateParam(input.start),
        'end_date': _dateParam(input.end),
        'reason': input.reason,
      });
      return true;
    });
    if (ok == true) {
      if (!mounted) return;
      _snack('Time off added.');
      await _refresh();
    }
  }

  Future<void> _deleteTimeOff(TimeOff entry) async {
    final ok = await _guard(() async {
      await SessionScope.of(context)
          .api
          .delete('/agent/time-off/${entry.id}/');
      return true;
    });
    if (ok == true) {
      if (!mounted) return;
      _snack('Time off removed.');
      await _refresh();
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
            child: FutureBuilder<_ScheduleData>(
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

                final data = snapshot.data ??
                    const _ScheduleData(<Availability>[], <TimeOff>[]);
                final windows = [...data.windows]
                  ..sort((a, b) {
                    final day = a.weekday.compareTo(b.weekday);
                    return day != 0 ? day : a.startTime.compareTo(b.startTime);
                  });

                return ListView(
                  padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
                  children: [
                    const ScreenHeader(
                      title: 'Working schedule',
                      subtitle:
                          'These hours decide which time slots clients can book.',
                    ),
                    const SizedBox(height: 18),
                    Row(
                      children: [
                        const Expanded(
                          child: Text(
                            'WEEKLY HOURS',
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w800,
                              letterSpacing: 1.4,
                              color: brandGoldDark,
                            ),
                          ),
                        ),
                        TextButton.icon(
                          onPressed: _working ? null : _addWindow,
                          icon: const Icon(Icons.add, size: 17),
                          label: const Text('Add window'),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    if (windows.isEmpty)
                      const EmptyState(
                        icon: Icons.calendar_month_outlined,
                        title: 'No working hours yet',
                        message:
                            'Clients cannot book you until at least one weekly '
                            'window is added.',
                      )
                    else
                      Container(
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: Theme.of(context)
                                .colorScheme
                                .outlineVariant,
                          ),
                        ),
                        child: Column(
                          children: [
                            for (var i = 0; i < windows.length; i++) ...[
                              if (i > 0) const Divider(height: 1),
                              ListTile(
                                dense: true,
                                title: Text(
                                  windows[i].weekdayLabel,
                                  style: const TextStyle(
                                    fontSize: 13.5,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                                subtitle: Text(
                                  windows[i].window,
                                  style: const TextStyle(fontSize: 12),
                                ),
                                trailing: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    Switch(
                                      value: windows[i].isActive,
                                      activeThumbColor: brandNavy,
                                      onChanged:
                                          _working ? null : (_) => _toggle(windows[i]),
                                    ),
                                    IconButton(
                                      tooltip: 'Delete window',
                                      onPressed: _working
                                          ? null
                                          : () => _deleteWindow(windows[i]),
                                      icon: const Icon(
                                        Icons.delete_outline,
                                        size: 20,
                                        color: Color(0xFF9B2C2C),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                    const SizedBox(height: 24),
                    Row(
                      children: [
                        const Expanded(
                          child: Text(
                            'TIME OFF',
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w800,
                              letterSpacing: 1.4,
                              color: brandGoldDark,
                            ),
                          ),
                        ),
                        TextButton.icon(
                          onPressed: _working ? null : _addTimeOff,
                          icon: const Icon(Icons.add, size: 17),
                          label: const Text('Add time off'),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    if (data.timeOff.isEmpty)
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 18,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: Theme.of(context)
                                .colorScheme
                                .outlineVariant,
                          ),
                        ),
                        child: const Text(
                          'No time off scheduled.',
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
                            color: Theme.of(context)
                                .colorScheme
                                .outlineVariant,
                          ),
                        ),
                        child: Column(
                          children: [
                            for (var i = 0;
                                i < data.timeOff.length;
                                i++) ...[
                              if (i > 0) const Divider(height: 1),
                              ListTile(
                                dense: true,
                                leading: const Icon(
                                  Icons.beach_access_outlined,
                                  size: 20,
                                  color: brandGoldDark,
                                ),
                                title: Text(
                                  '${data.timeOff[i].startDate} â†’ '
                                  '${data.timeOff[i].endDate}',
                                  style: const TextStyle(
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                                subtitle: Text(
                                  data.timeOff[i].reason.isEmpty
                                      ? 'No reason given'
                                      : data.timeOff[i].reason,
                                  style: const TextStyle(fontSize: 12),
                                ),
                                trailing: IconButton(
                                  tooltip: 'Remove',
                                  onPressed: _working
                                      ? null
                                      : () => _deleteTimeOff(data.timeOff[i]),
                                  icon: const Icon(
                                    Icons.delete_outline,
                                    size: 20,
                                    color: Color(0xFF9B2C2C),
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

class _WindowDialog extends StatefulWidget {
  const _WindowDialog({required this.weekdays});

  final List<String> weekdays;

  @override
  State<_WindowDialog> createState() => _WindowDialogState();
}

class _WindowDialogState extends State<_WindowDialog> {
  int _weekday = 0;
  TimeOfDay _start = const TimeOfDay(hour: 9, minute: 0);
  TimeOfDay _end = const TimeOfDay(hour: 17, minute: 0);

  Future<void> _pick(bool start) async {
    final picked = await showTimePicker(
      context: context,
      initialTime: start ? _start : _end,
    );
    if (picked == null || !mounted) return;
    setState(() {
      if (start) {
        _start = picked;
      } else {
        _end = picked;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Add working hours'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          DropdownButtonFormField<int>(
            initialValue: _weekday,
            decoration: const InputDecoration(labelText: 'Day'),
            items: [
              for (var i = 0; i < widget.weekdays.length; i++)
                DropdownMenuItem(value: i, child: Text(widget.weekdays[i])),
            ],
            onChanged: (value) => setState(() => _weekday = value ?? 0),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(
                child: OutlinedButton(
                  onPressed: () => _pick(true),
                  child: Text('From ${_start.format(context)}'),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: OutlinedButton(
                  onPressed: () => _pick(false),
                  child: Text('To ${_end.format(context)}'),
                ),
              ),
            ],
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Cancel'),
        ),
        FilledButton(
          onPressed: () => Navigator.of(context).pop(
            _WindowInput(_weekday, _start, _end),
          ),
          child: const Text('Add'),
        ),
      ],
    );
  }
}

class _TimeOffDialog extends StatefulWidget {
  const _TimeOffDialog();

  @override
  State<_TimeOffDialog> createState() => _TimeOffDialogState();
}

class _TimeOffDialogState extends State<_TimeOffDialog> {
  DateTime _start = DateTime.now().add(const Duration(days: 1));
  DateTime _end = DateTime.now().add(const Duration(days: 2));
  final _reason = TextEditingController();

  @override
  void dispose() {
    _reason.dispose();
    super.dispose();
  }

  Future<void> _pick(bool start) async {
    final picked = await showDatePicker(
      context: context,
      initialDate: start ? _start : _end,
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365)),
    );
    if (picked == null || !mounted) return;
    setState(() {
      if (start) {
        _start = picked;
      } else {
        _end = picked;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Add time off'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          OutlinedButton.icon(
            onPressed: () => _pick(true),
            icon: const Icon(Icons.event_outlined, size: 17),
            label: Text('From ${dateFormat.format(_start)}'),
          ),
          const SizedBox(height: 10),
          OutlinedButton.icon(
            onPressed: () => _pick(false),
            icon: const Icon(Icons.event_outlined, size: 17),
            label: Text('To ${dateFormat.format(_end)}'),
          ),
          const SizedBox(height: 14),
          TextField(
            controller: _reason,
            decoration: const InputDecoration(
              labelText: 'Reason (optional)',
              hintText: 'Leave, training, holidayâ€¦',
            ),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Cancel'),
        ),
        FilledButton(
          onPressed: () => Navigator.of(context).pop(
            _TimeOffInput(_start, _end, _reason.text.trim()),
          ),
          child: const Text('Add'),
        ),
      ],
    );
  }
}
