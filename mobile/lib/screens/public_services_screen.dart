import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class PublicServicesScreen extends StatefulWidget {
  const PublicServicesScreen({super.key, required this.onRequestQuote});

  final void Function(String service) onRequestQuote;

  @override
  State<PublicServicesScreen> createState() => _PublicServicesScreenState();
}

class _PublicServicesScreenState extends State<PublicServicesScreen> {
  Future<List<Service>>? _future;
  Service? _selected;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _future ??= _load();
  }

  Future<List<Service>> _load() async {
    final api = SessionScope.of(context).api;
    final data = await api.get('/services/');
    return resultsOf(data).map(Service.fromJson).toList();
  }

  void _retry() => setState(() => _future = _load());

  @override
  Widget build(BuildContext context) {
    final site = SessionScope.of(context).site;
    final currency = site?.currency ?? 'FCFA';
    final selected = _selected;
    if (selected != null) {
      return _ServiceDetail(
        service: selected,
        currency: currency,
        onBack: () => setState(() => _selected = null),
        onRequestQuote: () => widget.onRequestQuote(selected.title),
      );
    }

    return RefreshIndicator(
      onRefresh: () async {
        setState(() => _future = _load());
        await _future;
      },
      child: ListView(
        padding: const EdgeInsets.fromLTRB(18, 22, 18, 32),
        children: [
          const ScreenHeader(
            eyebrow: 'Our services',
            title: 'What we can do for you',
            subtitle: 'Practical, customised solutions — delivered end to end and supported after launch.',
          ),
          const SizedBox(height: 18),
          AsyncView<List<Service>>(
            future: _future!,
            onRetry: _retry,
            builder: (context, services) {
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
                    _ServiceTile(
                      service: service,
                      currency: currency,
                      onTap: () => setState(() => _selected = service),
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

class _ServiceTile extends StatelessWidget {
  const _ServiceTile({
    required this.service,
    required this.currency,
    required this.onTap,
  });

  final Service service;
  final String currency;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(18),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 46,
                    height: 46,
                    decoration: BoxDecoration(
                      color: colors.surfaceContainerLow,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      serviceIcon(service.icon),
                      color: colors.primary,
                    ),
                  ),
                  const Spacer(),
                  Icon(Icons.arrow_forward, color: colors.primary, size: 19),
                ],
              ),
              const SizedBox(height: 13),
              Text(
                service.title,
                style: TextStyle(
                  color: colors.onSurface,
                  fontFamily: 'Sora',
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                ),
              ),
              if (service.summary.isNotEmpty) ...[
                const SizedBox(height: 5),
                Text(
                  service.summary,
                  style: const TextStyle(
                    color: brandMuted,
                    fontSize: 13,
                    height: 1.45,
                  ),
                ),
              ],
              if ((service.priceFrom ?? 0) > 0) ...[
                const SizedBox(height: 13),
                Text(
                  'From ${money(service.priceFrom, currency: currency)}',
                  style: TextStyle(
                    color: colors.primary,
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
              const SizedBox(height: 12),
              Text(
                'View details',
                style: TextStyle(
                  color: colors.primary,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ServiceDetail extends StatelessWidget {
  const _ServiceDetail({
    required this.service,
    required this.currency,
    required this.onBack,
    required this.onRequestQuote,
  });

  final Service service;
  final String currency;
  final VoidCallback onBack;
  final VoidCallback onRequestQuote;

  @override
  Widget build(BuildContext context) {
    final site = SessionScope.of(context).site;
    final colors = Theme.of(context).colorScheme;
    return ListView(
      padding: const EdgeInsets.fromLTRB(18, 14, 18, 32),
      children: [
        TextButton.icon(
          onPressed: onBack,
          icon: const Icon(Icons.arrow_back, size: 18),
          label: const Text('All services'),
          style: TextButton.styleFrom(alignment: Alignment.centerLeft),
        ),
        const SizedBox(height: 12),
        Container(
          width: 54,
          height: 54,
          decoration: BoxDecoration(
            color: colors.primary,
            borderRadius: BorderRadius.circular(14),
          ),
          child: Icon(serviceIcon(service.icon), color: Colors.white, size: 26),
        ),
        const SizedBox(height: 16),
        Text(
          service.title,
          style: TextStyle(
            color: colors.onSurface,
            fontFamily: 'Sora',
            fontSize: 27,
            height: 1.15,
            fontWeight: FontWeight.w700,
          ),
        ),
        if (service.summary.isNotEmpty) ...[
          const SizedBox(height: 9),
          Text(
            service.summary,
            style: const TextStyle(
              color: brandMuted,
              fontSize: 16,
              height: 1.5,
            ),
          ),
        ],
        const SizedBox(height: 20),
        if (service.image != null && service.image!.isNotEmpty) ...[
          ClipRRect(
            borderRadius: BorderRadius.circular(16),
            child: Image.network(
              service.image!,
              height: 210,
              fit: BoxFit.cover,
              errorBuilder: (context, error, stackTrace) => const SizedBox(
                height: 90,
                child: Center(child: Text('Service image unavailable')),
              ),
            ),
          ),
          const SizedBox(height: 20),
        ],
        Text(
          service.description.isNotEmpty ? service.description : 'More detail about this service is coming soon. Contact us to discuss your specific needs.',
          style: const TextStyle(color: brandMuted, fontSize: 14, height: 1.6),
        ),
        if ((service.priceFrom ?? 0) > 0) ...[
          const SizedBox(height: 22),
          Card(
            color: colors.surfaceContainerLow,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Starting from',
                    style: TextStyle(color: brandMuted, fontSize: 12),
                  ),
                  const SizedBox(height: 3),
                  Text(
                    money(service.priceFrom, currency: currency),
                    style: TextStyle(
                      color: colors.onSurface,
                      fontFamily: 'Sora',
                      fontSize: 22,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
        const SizedBox(height: 20),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Interested in this service?',
                  style: TextStyle(
                    color: colors.onSurface,
                    fontFamily: 'Sora',
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 6),
                const Text(
                  "Send us a short brief and we'll reply with next steps.",
                  style: TextStyle(color: brandMuted, height: 1.4),
                ),
                const SizedBox(height: 14),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: onRequestQuote,
                    child: const Text('Request a quote'),
                  ),
                ),
                if (site?.contacts.isNotEmpty ?? false) ...[
                  const Divider(height: 24),
                  for (final contact in site!.contacts)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: Icon(
                        contact.kind == 'email'
                            ? Icons.email_outlined
                            : contact.kind == 'phone' || contact.kind == 'whatsapp'
                                ? Icons.chat_outlined
                                : Icons.link,
                        color: colors.primary,
                      ),
                      title: Text(contact.value),
                      subtitle: Text(
                        contact.isWhatsAppLink
                            ? 'Opens WhatsApp'
                            : contact.label.isNotEmpty
                                ? contact.label
                                : contact.kind,
                      ),
                      onTap: () => openExternalLink(context, contact.link),
                    ),
                ],
              ],
            ),
          ),
        ),
      ],
    );
  }
}
