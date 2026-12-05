import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class _SlotOption {
  const _SlotOption(this.iso, this.time);

  final String iso;
  final DateTime time;
}

class BookScreen extends StatefulWidget {
  const BookScreen({super.key, this.initialService, required this.onBooked});

  final Service? initialService;
  final VoidCallback onBooked;

  @override
  State<BookScreen> createState() => _BookScreenState();
}

class _BookScreenState extends State<BookScreen> {
  final _notes = TextEditingController();

  List<Service> _services = const [];
  List<Agent> _agents = const [];
  List<_SlotOption> _slots = const [];

  int? _serviceId;
  int? _agentId;
  DateTime _date = DateTime.now().add(const Duration(days: 1));
  _SlotOption? _slot;

  bool _loadingServices = true;
  bool _loadingAgents = false;
  bool _loadingSlots = false;
  bool _submitting = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _serviceId = widget.initialService?.id;
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_loadingServices && _services.isEmpty && _error == null) {
      _loadServices();
    }
  }

  @override
  void didUpdateWidget(covariant BookScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    final incoming = widget.initialService?.id;
    if (incoming != null && incoming != oldWidget.initialService?.id) {
      setState(() {
        _serviceId = incoming;
        _agents = const [];
        _agentId = null;
        _slots = const [];
        _slot = null;
      });
      _loadAgents();
    }
  }

  @override
  void dispose() {
    _notes.dispose();
    super.dispose();
  }

  ApiClient get _api => SessionScope.of(context).api;

  Future<void> _loadServices() async {
    setState(() {
      _loadingServices = true;
      _error = null;
    });
    try {
      final data = await _api.get('/services/');
      final services = resultsOf(data).map(Service.fromJson).toList();
      if (!mounted) return;
      setState(() {
        _services = services;
        _loadingServices = false;
        if (_serviceId == null ||
            !services.any((service) => service.id == _serviceId)) {
          _serviceId = services.isEmpty ? null : services.first.id;
        }
      });
      if (_serviceId != null) await _loadAgents();
    } on ApiException catch (error) {
      if (mounted) {
        setState(() {
          _loadingServices = false;
          _error = error.message;
        });
      }
    }
  }

  Future<void> _loadAgents() async {
    final serviceId = _serviceId;
    if (serviceId == null) return;

    setState(() {
      _loadingAgents = true;
      _agents = const [];
      _agentId = null;
      _slots = const [];
      _slot = null;
    });

    try {
      final data = await _api.get('/agents/', query: {'service': '$serviceId'});
      final agents = resultsOf(data).map(Agent.fromJson).toList();
      if (!mounted) return;
      setState(() {
        _agents = agents;
        _agentId = agents.isEmpty ? null : agents.first.id;
        _loadingAgents = false;
      });
      if (_agentId != null) await _loadSlots();
    } on ApiException catch (error) {
      if (mounted) {
        setState(() {
          _loadingAgents = false;
          _error = error.message;
        });
      }
    }
  }

  Future<void> _loadSlots() async {
    final serviceId = _serviceId;
    final agentId = _agentId;
    if (serviceId == null || agentId == null) return;

    setState(() {
      _loadingSlots = true;
      _slots = const [];
      _slot = null;
    });

    try {
      final data = await _api.get(
        '/agents/$agentId/slots/',
        query: {'service': '$serviceId', 'date': _dateParam(_date)},
      ) as Map<String, dynamic>;

      final slots = <_SlotOption>[
        for (final raw in (data['slots'] as List? ?? const []))
          if (raw is String) _SlotOption(raw, DateTime.parse(raw).toLocal()),
      ];

      if (!mounted) return;
      setState(() {
        _slots = slots;
        _loadingSlots = false;
      });
    } on ApiException catch (error) {
      if (mounted) {
        setState(() {
          _loadingSlots = false;
          _error = error.message;
        });
      }
    }
  }

  String _dateParam(DateTime date) {
    final month = date.month.toString().padLeft(2, '0');
    final day = date.day.toString().padLeft(2, '0');
    return '${date.year}-$month-$day';
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final picked = await showDatePicker(
      context: context,
      initialDate: _date,
      firstDate: DateTime(now.year, now.month, now.day),
      lastDate: now.add(const Duration(days: 90)),
      helpText: 'Select appointment date',
    );
    if (picked == null) return;
    setState(() => _date = picked);
    await _loadSlots();
  }

  Future<void> _submit() async {
    final serviceId = _serviceId;
    final agentId = _agentId;
    final slot = _slot;
    if (serviceId == null || agentId == null || slot == null) return;

    setState(() {
      _submitting = true;
      _error = null;
    });

    try {
      final data = await _api.post(
        '/bookings/',
        body: {
          'service': serviceId,
          'agent': agentId,
          'scheduled_for': slot.iso,
          'notes': _notes.text.trim(),
        },
      ) as Map<String, dynamic>;

      final booking = Booking.fromJson(data);
      if (!mounted) return;
      await showDialog<void>(
        context: context,
        builder: (context) => AlertDialog(
          title: const Text('Booking received'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Reference ${booking.reference}'),
              const SizedBox(height: 8),
              Text(
                '${booking.serviceName} on '
                '${dateTimeFormat.format(booking.scheduledFor)}.',
              ),
              const SizedBox(height: 8),
              const Text(
                'The team will confirm it shortly. You can follow it under '
                'Bookings.',
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('Got it'),
            ),
          ],
        ),
      );
      if (!mounted) return;
      _notes.clear();
      setState(() => _slot = null);
      widget.onBooked();
    } on ApiException catch (error) {
      if (mounted) setState(() => _error = error.message);
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
      children: [
        const ScreenHeader(
          eyebrow: 'Reservation',
          title: 'Book a service',
          subtitle: 'Pick the service, the agent and an open time.',
        ),
        if (_error != null) ...[
          const SizedBox(height: 14),
          ErrorView(message: _error!, onRetry: _loadServices),
        ],
        const SizedBox(height: 18),
        if (_loadingServices)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 40),
            child: Center(child: CircularProgressIndicator()),
          )
        else ...[
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(22),
              border: Border.all(
                color: Theme.of(context).colorScheme.outlineVariant,
              ),
              boxShadow: [
                BoxShadow(
                  color: brandNavy.withValues(alpha: 0.035),
                  blurRadius: 18,
                  offset: const Offset(0, 6),
                ),
              ],
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _label('Service'),
                _dropdown<int>(
                  value: _serviceId,
                  hint: 'Choose a service',
                  items: [
                    for (final service in _services)
                      DropdownMenuItem(
                        value: service.id,
                        child: Text(service.title),
                      ),
                  ],
                  onChanged: (value) {
                    if (value == null || value == _serviceId) return;
                    setState(() => _serviceId = value);
                    _loadAgents();
                  },
                ),
                const SizedBox(height: 16),
                _label('Agent'),
                if (_loadingAgents)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 12),
                    child: LinearProgressIndicator(minHeight: 2),
                  )
                else if (_agents.isEmpty)
                  const _Hint(
                    'No agent currently offers this service. Try another service.',
                  )
                else
                  _dropdown<int>(
                    value: _agentId,
                    hint: 'Choose an agent',
                    items: [
                      for (final agent in _agents)
                        DropdownMenuItem(
                          value: agent.id,
                          child: Text(agent.name),
                        ),
                    ],
                    onChanged: (value) {
                      if (value == null || value == _agentId) return;
                      setState(() => _agentId = value);
                      _loadSlots();
                    },
                  ),
                const SizedBox(height: 16),
                _label('Date'),
                OutlinedButton.icon(
                  onPressed: _agentId == null ? null : _pickDate,
                  icon: const Icon(Icons.calendar_today_outlined, size: 18),
                  label: Align(
                    alignment: Alignment.centerLeft,
                    child: Text(dateFormat.format(_date)),
                  ),
                  style: OutlinedButton.styleFrom(
                    alignment: Alignment.centerLeft,
                    padding: const EdgeInsets.symmetric(horizontal: 14),
                  ),
                ),
                const SizedBox(height: 16),
                _label('Available times'),
                if (_agentId == null)
                  const _Hint('Choose an agent to see open times.')
                else if (_loadingSlots)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 12),
                    child: LinearProgressIndicator(minHeight: 2),
                  )
                else if (_slots.isEmpty)
                  const _Hint('No open times on this date. Try another day.')
                else
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final option in _slots)
                        ChoiceChip(
                          label: Text(timeFormat.format(option.time)),
                          selected: _slot?.iso == option.iso,
                          selectedColor: brandNavy,
                          backgroundColor: Colors.white,
                          side: BorderSide(
                            color: _slot?.iso == option.iso
                                ? brandNavy
                                : Theme.of(context).colorScheme.outlineVariant,
                          ),
                          labelStyle: TextStyle(
                            fontSize: 12.5,
                            fontWeight: FontWeight.w600,
                            color: _slot?.iso == option.iso
                                ? Colors.white
                                : brandInk,
                          ),
                          onSelected: (_) => setState(() => _slot = option),
                        ),
                    ],
                  ),
                const SizedBox(height: 16),
                _label('Notes (optional)'),
                TextField(
                  controller: _notes,
                  maxLines: 3,
                  decoration: const InputDecoration(
                    hintText: 'Anything we should know before the appointment?',
                  ),
                ),
                const SizedBox(height: 20),
                FilledButton(
                  onPressed: _submitting ? null : _submit,
                  child: _submitting
                      ? const SizedBox(
                          height: 20,
                          width: 20,
                          child: CircularProgressIndicator(
                            strokeWidth: 2.2,
                            color: Colors.white,
                          ),
                        )
                      : Text(
                          _slot == null
                              ? 'Select a time to continue'
                              : 'Request booking',
                        ),
                ),
                const SizedBox(height: 10),
                Text(
                  'Requests stay pending until the team confirms them.',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontSize: 11.5,
                    color: Colors.black.withValues(alpha: 0.45),
                  ),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  Widget _label(String text) => Padding(
    padding: const EdgeInsets.only(bottom: 6),
    child: Text(
      text,
      style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
    ),
  );

  Widget _dropdown<T>({
    required T? value,
    required String hint,
    required List<DropdownMenuItem<T>> items,
    required ValueChanged<T?> onChanged,
  }) {
    return InputDecorator(
      decoration: const InputDecoration(
        contentPadding: EdgeInsets.symmetric(horizontal: 14, vertical: 4),
      ),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<T>(
          value: value,
          isExpanded: true,
          hint: Text(hint),
          items: items,
          onChanged: onChanged,
        ),
      ),
    );
  }
}

class _Hint extends StatelessWidget {
  const _Hint(this.text);

  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
      ),
      child: Text(
        text,
        style: const TextStyle(fontSize: 12.5, color: Color(0xFF6B7280)),
      ),
    );
  }
}
