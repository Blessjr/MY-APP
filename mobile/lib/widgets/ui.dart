import 'package:material_ui/material_ui.dart';
import 'package:intl/intl.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';

final dateTimeFormat = DateFormat('EEE d MMM, HH:mm');
final dateFormat = DateFormat('d MMM yyyy');
final timeFormat = DateFormat('HH:mm');
final moneyFormat = NumberFormat.decimalPattern();

String money(double? value, {String currency = 'FCFA'}) {
  if (value == null) return 'On request';
  return '${moneyFormat.format(value)} $currency';
}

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
    case 'shield':
      return Icons.verified_user_outlined;
    case 'clock':
      return Icons.schedule_outlined;
    case 'check':
      return Icons.check_circle_outline;
    default:
      return Icons.design_services_outlined;
  }
}

Future<void> openExternalLink(BuildContext context, String value) async {
  final uri = Uri.tryParse(value);
  if (uri == null || !uri.hasScheme) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('This contact link is not available.')),
    );
    return;
  }

  bool opened;
  try {
    opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
  } on PlatformException catch (error) {
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(error.message ?? 'Could not open this link.')),
    );
    return;
  }

  if (!context.mounted || opened) return;
  ScaffoldMessenger.of(context).showSnackBar(
    const SnackBar(content: Text('No app is available to open this link.')),
  );
}

class BrandMark extends StatelessWidget {
  const BrandMark({super.key, this.size = 44, this.light = false});

  final double size;
  final bool light;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: size,
      width: size,
      decoration: BoxDecoration(
        color: light ? Colors.white : brandNavy,
        borderRadius: BorderRadius.circular(size * 0.28),
        boxShadow: light
            ? null
            : [
                BoxShadow(
                  color: brandNavy.withValues(alpha: 0.14),
                  blurRadius: 12,
                  offset: const Offset(0, 4),
                ),
              ],
      ),
      alignment: Alignment.center,
      child: Text(
        'N',
        style: TextStyle(
          color: light ? brandNavy : brandGold,
          fontSize: size * 0.45,
          fontWeight: FontWeight.w800,
        ),
      ),
    );
  }
}

class CompanyMark extends StatelessWidget {
  const CompanyMark({super.key, required this.site, this.size = 38});

  final PublicSite? site;
  final double size;

  @override
  Widget build(BuildContext context) {
    final logo = site?.logo;
    if (logo == null) return BrandMark(size: size);
    return ClipRRect(
      borderRadius: BorderRadius.circular(size * 0.2),
      child: Image.network(
        logo,
        width: size,
        height: size,
        fit: BoxFit.contain,
        errorBuilder: (context, error, stackTrace) => BrandMark(size: size),
      ),
    );
  }
}

class StatusChip extends StatelessWidget {
  const StatusChip({super.key, required this.booking});

  final Booking booking;

  @override
  Widget build(BuildContext context) {
    late final Color bg;
    late final Color fg;
    if (booking.isCompleted) {
      bg = const Color(0xFFE7F5EC);
      fg = const Color(0xFF17703A);
    } else if (booking.isConfirmed) {
      bg = const Color(0xFFE8EFFF);
      fg = const Color(0xFF1D4ED8);
    } else if (booking.isCancelled) {
      bg = const Color(0xFFEDEFF2);
      fg = const Color(0xFF5B6472);
    } else {
      bg = const Color(0xFFFDF3E1);
      fg = brandGoldDark;
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        booking.statusLabel,
        style: TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: fg),
      ),
    );
  }
}

class EmptyState extends StatelessWidget {
  const EmptyState({
    super.key,
    required this.icon,
    required this.title,
    this.message,
    this.action,
  });

  final IconData icon;
  final String title;
  final String? message;
  final Widget? action;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
      ),
      child: Column(
        children: [
          Container(
            height: 58,
            width: 58,
            decoration: BoxDecoration(
              color: brandSurface,
              borderRadius: BorderRadius.circular(19),
            ),
            child: Icon(icon, size: 27, color: brandNavy),
          ),
          const SizedBox(height: 16),
          Text(
            title,
            textAlign: TextAlign.center,
            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800),
          ),
          if (message != null) ...[
            const SizedBox(height: 6),
            Text(
              message!,
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 13,
                color: brandMuted,
                height: 1.45,
              ),
            ),
          ],
          if (action != null) ...[const SizedBox(height: 16), action!],
        ],
      ),
    );
  }
}

class ErrorView extends StatelessWidget {
  const ErrorView({super.key, required this.message, this.onRetry});

  final String message;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: const Color(0xFFFDECEA),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFFF3C2BC)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.error_outline, size: 18, color: Color(0xFFB3261E)),
              SizedBox(width: 8),
              Text(
                'Something went wrong',
                style: TextStyle(
                  fontWeight: FontWeight.w700,
                  color: Color(0xFF8C1D18),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(message, style: const TextStyle(fontSize: 13)),
          if (onRetry != null) ...[
            const SizedBox(height: 12),
            OutlinedButton(
              onPressed: onRetry,
              style: OutlinedButton.styleFrom(
                minimumSize: const Size(0, 42),
                foregroundColor: const Color(0xFF8C1D18),
                side: const BorderSide(color: Color(0xFFE3A9A2)),
              ),
              child: const Text('Try again'),
            ),
          ],
        ],
      ),
    );
  }
}

class ScreenHeader extends StatelessWidget {
  const ScreenHeader({
    super.key,
    required this.title,
    this.subtitle,
    this.action,
    this.onDark = false,
    this.eyebrow,
  });

  final String title;
  final String? subtitle;
  final Widget? action;
  final bool onDark;
  final String? eyebrow;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final color = onDark ? Colors.white : colors.onSurface;
    final muted = onDark ? Colors.white70 : brandMuted;
    final eyebrowColor = onDark
        ? colors.secondary
        : Color.lerp(colors.secondary, Colors.black, 0.38)!;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (eyebrow != null) ...[
                Text(
                  eyebrow!.toUpperCase(),
                  style: TextStyle(
                    color: eyebrowColor,
                    fontSize: 10,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 1.6,
                  ),
                ),
                const SizedBox(height: 7),
              ],
              Text(
                title,
                style: TextStyle(
                  fontSize: 25,
                  fontWeight: FontWeight.w800,
                  letterSpacing: -0.7,
                  height: 1.12,
                  fontFamily: 'Sora',
                  color: color,
                ),
              ),
              if (subtitle != null) ...[
                const SizedBox(height: 7),
                Text(
                  subtitle!,
                  style: TextStyle(fontSize: 13.5, color: muted, height: 1.4),
                ),
              ],
            ],
          ),
        ),
        ?action,
      ],
    );
  }
}

class InfoBanner extends StatelessWidget {
  const InfoBanner({
    super.key,
    required this.text,
    this.icon = Icons.info_outline,
  });

  final String text;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      decoration: BoxDecoration(
        color: const Color(0xFFFBF6EB),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFEAD9B4)),
      ),
      child: Row(
        children: [
          Icon(icon, size: 18, color: brandGoldDark),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              text,
              style: const TextStyle(fontSize: 12.5, color: Color(0xFF6B5320)),
            ),
          ),
        ],
      ),
    );
  }
}

/// Consistent loading, error and data rendering for a FutureBuilder.
class AsyncView<T> extends StatelessWidget {
  const AsyncView({
    super.key,
    required this.future,
    required this.builder,
    this.onRetry,
    this.loading,
  });

  final Future<T> future;
  final Widget Function(BuildContext context, T data) builder;
  final VoidCallback? onRetry;
  final Widget? loading;

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<T>(
      future: future,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return loading ??
              const Padding(
                padding: EdgeInsets.all(40),
                child: Center(child: CircularProgressIndicator()),
              );
        }
        if (snapshot.hasError) {
          final error = snapshot.error;
          return ErrorView(
            message: error is ApiException ? error.message : '$error',
            onRetry: onRetry,
          );
        }
        return builder(context, snapshot.data as T);
      },
    );
  }
}
