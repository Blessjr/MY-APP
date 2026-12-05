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
        padding: const EdgeInsets.fromLTRB(16, 20, 16, 32),
        children: [
          _WelcomeCard(firstName: firstName),
          const SizedBox(height: 26),
          const ScreenHeader(
            eyebrow: 'Explore',
            title: 'Services for your business',
            subtitle: 'Thoughtful digital solutions, delivered by our team.',
          ),
          const SizedBox(height: 16),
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
                  message: error is ApiException ? error.message : '$error',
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

class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard({required this.firstName});

  final String firstName;

  @override
  Widget build(BuildContext context) {
    return Container(
      clipBehavior: Clip.antiAlias,
      padding: const EdgeInsets.all(22),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [brandNavy, Color(0xFF173766)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(24),
        boxShadow: [
          BoxShadow(
            color: brandNavy.withValues(alpha: 0.14),
            blurRadius: 22,
            offset: const Offset(0, 10),
          ),
        ],
      ),
      child: Stack(
        children: [
          Positioned(
            right: -44,
            top: -60,
            child: Container(
              height: 190,
              width: 190,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(
                  color: brandGold.withValues(alpha: 0.20),
                  width: 28,
                ),
              ),
            ),
          ),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    height: 30,
                    width: 30,
                    decoration: BoxDecoration(
                      color: Colors.white.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: const Icon(
                      Icons.auto_awesome_outlined,
                      size: 16,
                      color: brandGold,
                    ),
                  ),
                  const SizedBox(width: 9),
                  const Text(
                    'YOUR NOVENTIQ PORTAL',
                    style: TextStyle(
                      color: Colors.white70,
                      fontSize: 9.5,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.5,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              Text(
                'Welcome, $firstName.',
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 25,
                  height: 1.1,
                  fontWeight: FontWeight.w800,
                  letterSpacing: -0.6,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Let’s turn your next idea into something exceptional.',
                style: TextStyle(
                  color: Color(0xFFD8E0EB),
                  fontSize: 13,
                  height: 1.45,
                ),
              ),
            ],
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
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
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
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                height: 50,
                width: 50,
                decoration: BoxDecoration(
                  color: brandSurface,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Icon(
                  serviceIcon(service.icon),
                  color: brandNavy,
                  size: 24,
                ),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      service.title,
                      style: const TextStyle(
                        fontSize: 16,
                        height: 1.2,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    if (service.summary.isNotEmpty) ...[
                      const SizedBox(height: 3),
                      Text(
                        service.summary,
                        style: const TextStyle(
                          fontSize: 13,
                          color: brandMuted,
                          height: 1.45,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          const Divider(height: 1),
          const SizedBox(height: 13),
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
                  fontSize: 13,
                  fontWeight: FontWeight.w800,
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
              child: const Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text('Book this service'),
                  SizedBox(width: 8),
                  Icon(Icons.arrow_forward_rounded, size: 17),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _meta(IconData icon, String text) {
    return Row(
      children: [
        Icon(icon, size: 15, color: brandGoldDark),
        const SizedBox(width: 5),
        Text(text, style: const TextStyle(fontSize: 12, color: brandMuted)),
      ],
    );
  }
}
