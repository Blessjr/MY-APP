import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

IconData serviceIcon(String name) {
  switch (name) {
    case 'pen':
      return Icons.draw_outlined;
    case 'image':
      return Icons.image_outlined;
    case 'palette':
      return Icons.palette_outlined;
    case 'code-app':
      return Icons.devices_outlined;
    case 'wrench':
      return Icons.build_outlined;
    case 'gear':
      return Icons.settings_outlined;
    case 'headset':
      return Icons.support_agent_outlined;
    default:
      return Icons.design_services_outlined;
  }
}

class ServicesScreen extends StatefulWidget {
  const ServicesScreen({super.key, required this.onBook});

  final void Function(Service service) onBook;

  @override
  State<ServicesScreen> createState() => _ServicesScreenState();
}

class _ServicesScreenState extends State<ServicesScreen> {
  Future<List<Service>>? _future;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _future ??= _load();
  }

  Future<List<Service>> _load() async {
    final data = await SessionScope.of(context).api.get('/services/');
    return resultsOf(data).map(Service.fromJson).toList();
  }

  Future<void> _refresh() async {
    setState(() => _future = _load());
    await _future;
  }

  @override
  Widget build(BuildContext context) {
    final user = SessionScope.of(context).user!;
    final firstName = user.name.split(' ').first;

    return RefreshIndicator(
      onRefresh: _refresh,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
        children: [
          ScreenHeader(
            title: 'Hello, $firstName',
            subtitle: 'Choose a service and book a time that works for you.',
          ),
          const SizedBox(height: 18),
          const Text(
            'OUR SERVICES',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w800,
              letterSpacing: 1.4,
              color: brandGoldDark,
            ),
          ),
          const SizedBox(height: 10),
          FutureBuilder<List<Service>>(
            future: _future,
            builder: (context, snapshot) {
              if (snapshot.connectionState == ConnectionState.waiting) {
                return const Padding(
                  padding: EdgeInsets.symmetric(vertical: 40),
                  child: Center(child: CircularProgressIndicator()),
                );
              }
              if (snapshot.hasError) {
                final error = snapshot.error;
                return ErrorView(
                  message:
                      error is ApiException ? error.message : '$error',
                  onRetry: () => setState(() => _future = _load()),
                );
              }
              final services = snapshot.data ?? const <Service>[];
              if (services.isEmpty) {
                return const EmptyState(
                  icon: Icons.design_services_outlined,
                  title: 'No services published yet',
                  message: 'Please check back shortly.',
                );
              }
              return Column(
                children: [
                  for (final service in services) ...[
                    _ServiceCard(
                      service: service,
                      onBook: () => widget.onBook(service),
                    ),
                    const SizedBox(height: 12),
                  ],
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}

class _ServiceCard extends StatelessWidget {
  const _ServiceCard({required this.service, required this.onBook});

  final Service service;
  final VoidCallback onBook;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                height: 44,
                width: 44,
                decoration: BoxDecoration(
                  color: brandNavy.withValues(alpha: 0.06),
                  borderRadius: BorderRadius.circular(13),
                ),
                child: Icon(
                  serviceIcon(service.icon),
                  color: brandNavy,
                  size: 22,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      service.title,
                      style: const TextStyle(
                        fontSize: 15.5,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    if (service.summary.isNotEmpty) ...[
                      const SizedBox(height: 3),
                      Text(
                        service.summary,
                        style: const TextStyle(
                          fontSize: 12.5,
                          color: Color(0xFF5B6472),
                          height: 1.35,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            children: [
              _meta(Icons.schedule, '${service.durationMinutes} min'),
              const SizedBox(width: 14),
              _meta(
                Icons.support_agent,
                '${service.agentCount} agent${service.agentCount == 1 ? '' : 's'}',
              ),
              const Spacer(),
              Text(
                service.priceFrom == null
                    ? 'On request'
                    : 'from ${money(service.priceFrom)}',
                style: const TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                  color: brandGoldDark,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          SizedBox(
            width: double.infinity,
            child: OutlinedButton(
              onPressed: onBook,
              style: OutlinedButton.styleFrom(minimumSize: const Size(0, 44)),
              child: const Text('Book this service'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _meta(IconData icon, String text) {
    return Row(
      children: [
        Icon(icon, size: 14, color: const Color(0xFF8A8F98)),
        const SizedBox(width: 5),
        Text(
          text,
          style: const TextStyle(fontSize: 12, color: Color(0xFF5B6472)),
        ),
      ],
    );
  }
}
