import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class PublicHomeScreen extends StatefulWidget {
  const PublicHomeScreen({
    super.key,
    required this.onServices,
    required this.onContact,
    required this.onSignIn,
  });

  final VoidCallback onServices;
  final VoidCallback onContact;
  final VoidCallback onSignIn;

  @override
  State<PublicHomeScreen> createState() => _PublicHomeScreenState();
}

class _PublicHomeScreenState extends State<PublicHomeScreen> {
  Future<List<Service>>? _services;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _services ??= _loadServices();
  }

  Future<List<Service>> _loadServices() async {
    final api = SessionScope.of(context).api;
    final data = await api.get('/services/');
    return resultsOf(data).map(Service.fromJson).toList();
  }

  Future<void> _refresh() async {
    final session = SessionScope.of(context);
    setState(() => _services = _loadServices());
    await Future.wait([_services!, session.refreshSite()]);
  }

  @override
  Widget build(BuildContext context) {
    final session = SessionScope.of(context);
    final site = session.site;
    if (site == null) {
      if (session.siteLoading) {
        return const Center(child: CircularProgressIndicator());
      }
      return Padding(
        padding: const EdgeInsets.all(20),
        child: Center(
          child: ErrorView(
            message: session.siteError ?? 'Public site content is unavailable.',
            onRetry: session.refreshSite,
          ),
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _refresh,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(18, 18, 18, 32),
        children: [
          _HeroSection(
            site: site,
            onServices: widget.onServices,
            onContact: widget.onContact,
          ),
          if (site.highlights.isNotEmpty) ...[
            const SizedBox(height: 32),
            ScreenHeader(
              eyebrow: 'Why clients choose us',
              title: 'Good work, backed by good people',
              subtitle: 'A practical team focused on the outcome you need.',
            ),
            const SizedBox(height: 14),
            for (final highlight in site.highlights) ...[
              _HighlightTile(highlight: highlight),
              const SizedBox(height: 10),
            ],
          ],
          const SizedBox(height: 28),
          _ServicesSection(
            future: _services!,
            site: site,
            onRetry: () => setState(() => _services = _loadServices()),
            onViewAll: widget.onServices,
          ),
          const SizedBox(height: 30),
          const _ProcessSection(),
          const SizedBox(height: 30),
          _WhySection(site: site),
          const SizedBox(height: 30),
          _ContactSection(
            site: site,
            onContact: widget.onContact,
            onSignIn: widget.onSignIn,
          ),
        ],
      ),
    );
  }
}

class _HeroSection extends StatelessWidget {
  const _HeroSection({
    required this.site,
    required this.onServices,
    required this.onContact,
  });

  final PublicSite site;
  final VoidCallback onServices;
  final VoidCallback onContact;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final description = site.shortDescription.isNotEmpty
        ? site.shortDescription
        : 'We design, build and support the digital tools your business needs — reliably, professionally and on time.';

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (site.tagline.isNotEmpty) ...[
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(999),
              border: Border.all(color: colors.outlineVariant),
            ),
            child: Text(
              site.tagline,
              style: TextStyle(
                color: colors.primary,
                fontSize: 12,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          const SizedBox(height: 18),
        ],
        Text.rich(
          TextSpan(
            children: [
              const TextSpan(text: 'Technology built around '),
              TextSpan(
                text: 'your vision',
                style: TextStyle(
                  color: Color.lerp(colors.secondary, Colors.black, 0.38),
                ),
              ),
              const TextSpan(text: '.'),
            ],
          ),
          style: TextStyle(
            color: colors.onSurface,
            fontFamily: 'Sora',
            fontSize: 32,
            height: 1.12,
            fontWeight: FontWeight.w700,
            letterSpacing: -0.8,
          ),
        ),
        const SizedBox(height: 12),
        Text(
          description,
          style: TextStyle(color: brandMuted, fontSize: 15, height: 1.5),
        ),
        const SizedBox(height: 20),
        Wrap(
          spacing: 10,
          runSpacing: 10,
          children: [
            FilledButton.icon(
              onPressed: onContact,
              icon: const Icon(Icons.arrow_forward, size: 17),
              label: const Text('Start a project'),
              style: FilledButton.styleFrom(
                backgroundColor: colors.primary,
                padding: const EdgeInsets.symmetric(horizontal: 18),
              ),
            ),
            OutlinedButton(
              onPressed: onServices,
              child: const Text('Explore services'),
            ),
          ],
        ),
        const SizedBox(height: 22),
        Container(
          padding: const EdgeInsets.symmetric(vertical: 15),
          decoration: BoxDecoration(
            border: Border(
              top: BorderSide(color: colors.outlineVariant),
              bottom: BorderSide(color: colors.outlineVariant),
            ),
          ),
          child: Row(
            children: [
              Expanded(
                child: _Stat(label: 'Services', value: '${site.serviceCount}'),
              ),
              Expanded(
                child: _Stat(label: 'Specialists', value: '${site.agentCount}'),
              ),
              const Expanded(
                child: _Stat(label: 'Approach', value: 'End-to-end'),
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        if (site.heroImage.isNotEmpty)
          Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 300),
              child: Container(
                padding: const EdgeInsets.all(7),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(18),
                  border: Border.all(color: colors.outlineVariant),
                  boxShadow: [
                    BoxShadow(
                      color: colors.primary.withValues(alpha: 0.1),
                      blurRadius: 20,
                      offset: const Offset(0, 8),
                    ),
                  ],
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Image.network(
                    site.heroImage,
                    fit: BoxFit.contain,
                    loadingBuilder: (context, child, progress) {
                      if (progress == null) return child;
                      return const SizedBox(
                        height: 280,
                        child: Center(child: CircularProgressIndicator()),
                      );
                    },
                    errorBuilder: (context, error, stackTrace) => SizedBox(
                      height: 280,
                      child: Center(
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(
                              Icons.image_not_supported_outlined,
                              color: colors.primary,
                              size: 32,
                            ),
                            const SizedBox(height: 8),
                            const Text('Flyer image unavailable'),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

class _Stat extends StatelessWidget {
  const _Stat({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(
            color: brandMuted,
            fontSize: 10,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 5),
        Text(
          value,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: TextStyle(
            color: Theme.of(context).colorScheme.onSurface,
            fontFamily: 'Sora',
            fontSize: 17,
            fontWeight: FontWeight.w700,
          ),
        ),
      ],
    );
  }
}

class _HighlightTile extends StatelessWidget {
  const _HighlightTile({required this.highlight});

  final PublicHighlight highlight;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(15),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(serviceIcon(highlight.icon), color: colors.primary, size: 22),
            const SizedBox(width: 13),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    highlight.title,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                  if (highlight.description.isNotEmpty) ...[
                    const SizedBox(height: 3),
                    Text(
                      highlight.description,
                      style: const TextStyle(
                        color: brandMuted,
                        fontSize: 13,
                        height: 1.4,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ServicesSection extends StatelessWidget {
  const _ServicesSection({
    required this.future,
    required this.site,
    required this.onRetry,
    required this.onViewAll,
  });

  final Future<List<Service>> future;
  final PublicSite site;
  final VoidCallback onRetry;
  final VoidCallback onViewAll;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        ScreenHeader(
          eyebrow: 'What we do',
          title: 'Services built for real business needs',
          subtitle: 'From brand identity to custom software, every engagement starts with understanding the problem.',
          action: TextButton(
            onPressed: onViewAll,
            child: const Text('View all'),
          ),
        ),
        const SizedBox(height: 14),
        AsyncView<List<Service>>(
          future: future,
          onRetry: onRetry,
          builder: (context, services) {
            if (services.isEmpty) {
              return const EmptyState(
                icon: Icons.design_services_outlined,
                title: 'No services published yet',
                message: 'Please check back shortly.',
              );
            }
            final featured = services
                .where((service) => service.isFeatured)
                .take(6)
                .toList();
            final visible = featured.isNotEmpty
                ? featured
                : services.take(8).toList();
            return Column(
              children: [
                for (final service in visible) ...[
                  _ServicePreview(
                    service: service,
                    currency: site.currency,
                    onTap: onViewAll,
                  ),
                  const SizedBox(height: 10),
                ],
              ],
            );
          },
        ),
      ],
    );
  }
}

class _ServicePreview extends StatelessWidget {
  const _ServicePreview({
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
    final price = service.priceFrom;
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Container(
                width: 46,
                height: 46,
                decoration: BoxDecoration(
                  color: colors.surfaceContainerLow,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(serviceIcon(service.icon), color: colors.primary),
              ),
              const SizedBox(width: 13),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      service.title,
                      style: const TextStyle(fontWeight: FontWeight.w700),
                    ),
                    if (service.summary.isNotEmpty) ...[
                      const SizedBox(height: 4),
                      Text(
                        service.summary,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: brandMuted,
                          fontSize: 12,
                          height: 1.4,
                        ),
                      ),
                    ],
                    const SizedBox(height: 7),
                    Text(
                      price != null && price > 0
                          ? 'From ${money(price, currency: currency)}'
                          : '${service.durationMinutes} min session',
                      style: TextStyle(
                        color: colors.primary,
                        fontSize: 11,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              Icon(Icons.chevron_right, color: colors.primary),
            ],
          ),
        ),
      ),
    );
  }
}

class _ProcessSection extends StatelessWidget {
  const _ProcessSection();

  static const _steps = [
    (
      title: 'Discover',
      description: 'We listen, ask questions and define the real problem before proposing a solution.',
    ),
    (
      title: 'Design & build',
      description: 'You get regular updates and working previews, so feedback shapes the product early.',
    ),
    (
      title: 'Launch & support',
      description: 'We ship, monitor and stay available — fixing issues and helping your team grow with it.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const ScreenHeader(
          eyebrow: 'How we work',
          title: 'A clear process, from first call to launch',
          subtitle: 'No jargon, no surprises. You always know what is happening and what comes next.',
        ),
        const SizedBox(height: 14),
        for (var index = 0; index < _steps.length; index++) ...[
          Card(
            color: colors.surfaceContainerLow,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '0${index + 1}',
                    style: TextStyle(
                      color: colors.secondary,
                      fontFamily: 'Sora',
                      fontSize: 24,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _steps[index].title,
                          style: const TextStyle(
                            fontFamily: 'Sora',
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 5),
                        Text(
                          _steps[index].description,
                          style: const TextStyle(
                            color: brandMuted,
                            fontSize: 13,
                            height: 1.45,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
          if (index != _steps.length - 1) const SizedBox(height: 10),
        ],
      ],
    );
  }
}

class _WhySection extends StatelessWidget {
  const _WhySection({required this.site});

  final PublicSite site;

  static const _reasons = [
    ('Clear communication.', 'Plain-language updates at every stage.'),
    ('Built to last.', 'Maintainable work, documented and supported.'),
    ('On your side.', 'Advice focused on your goals, not upsells.'),
  ];

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final pillars = site.pillars;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.primary,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ScreenHeader(
            eyebrow: 'Why ${site.businessName}',
            title: 'A partner, not just a vendor.',
            subtitle: site.shortDescription.isNotEmpty ? site.shortDescription : 'We work alongside your team, take ownership of the outcome, and stay available after launch.',
            onDark: true,
          ),
          const SizedBox(height: 20),
          for (final reason in _reasons) ...[
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(Icons.check, color: colors.secondary, size: 19),
                const SizedBox(width: 9),
                Expanded(
                  child: RichText(
                    text: TextSpan(
                      style: const TextStyle(
                        color: Colors.white70,
                        height: 1.45,
                      ),
                      children: [
                        TextSpan(
                          text: reason.$1,
                          style: const TextStyle(
                            color: Colors.white,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        TextSpan(text: ' ${reason.$2}'),
                      ],
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
          ],
          if (pillars.isNotEmpty) ...[
            const Divider(color: Colors.white24, height: 24),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final pillar in pillars)
                  Chip(
                    label: Text(pillar),
                    backgroundColor: Colors.white.withValues(alpha: 0.1),
                    side: BorderSide.none,
                    labelStyle: const TextStyle(color: Colors.white),
                  ),
              ],
            ),
          ],
          const SizedBox(height: 10),
          Text(
            '24/7 Support',
            style: TextStyle(
              color: colors.secondary,
              fontFamily: 'Sora',
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _ContactSection extends StatelessWidget {
  const _ContactSection({
    required this.site,
    required this.onContact,
    required this.onSignIn,
  });

  final PublicSite site;
  final VoidCallback onContact;
  final VoidCallback onSignIn;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surfaceContainerLow,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: colors.outlineVariant),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            site.motto.isNotEmpty ? site.motto : "Let's work together.",
            style: TextStyle(
              color: colors.onSurface,
              fontFamily: 'Sora',
              fontSize: 23,
              height: 1.2,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 8),
          const Text(
            "Tell us what you're trying to build or fix. We'll come back with a clear plan and a straight answer.",
            style: TextStyle(color: brandMuted, height: 1.45),
          ),
          const SizedBox(height: 16),
          FilledButton(onPressed: onContact, child: const Text('Get in touch')),
          TextButton(
            onPressed: onSignIn,
            child: const Text('Sign in or create an account'),
          ),
          if (site.contacts.isNotEmpty) ...[
            const Divider(height: 24),
            for (final contact in site.contacts.take(2))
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
                title: Text(
                  contact.label.isNotEmpty ? contact.label : contact.kind,
                ),
                subtitle: Text(contact.value),
                onTap: () => openExternalLink(context, contact.link),
              ),
          ],
        ],
      ),
    );
  }
}
