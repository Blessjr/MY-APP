import 'package:material_ui/material_ui.dart';

import '../core/theme.dart';
import '../models/models.dart';
import 'ui.dart';

class BookingCard extends StatelessWidget {
  const BookingCard({
    super.key,
    required this.booking,
    this.showActions = false,
    this.showClient = false,
    this.currency = 'FCFA',
    this.onStatus,
    this.onCancel,
  });

  final Booking booking;
  final bool showActions;
  final bool showClient;
  final String currency;
  final void Function(String status)? onStatus;
  final VoidCallback? onCancel;

  @override
  Widget build(BuildContext context) {
    final muted = Theme.of(context).colorScheme.outlineVariant;

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: muted),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  booking.serviceName,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              StatusChip(booking: booking),
            ],
          ),
          const SizedBox(height: 10),
          _iconRow(
            Icons.event_outlined,
            '${dateTimeFormat.format(booking.scheduledFor)}'
            ' Â· ${booking.durationMinutes} min',
          ),
          if (showClient && booking.clientName.isNotEmpty)
            _iconRow(Icons.person_outline, booking.clientName),
          if (!showClient && booking.agentName.isNotEmpty)
            _iconRow(Icons.support_agent, 'with ${booking.agentName}'),
          if (booking.price != null)
            _iconRow(
              Icons.payments_outlined,
              money(booking.price, currency: currency),
            ),
          if (booking.notes.trim().isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(
                booking.notes,
                style: const TextStyle(
                  fontSize: 12.5,
                  color: Color(0xFF5B6472),
                  fontStyle: FontStyle.italic,
                ),
              ),
            ),
          const SizedBox(height: 10),
          Row(
            children: [
              Expanded(
                child: Text(
                  booking.reference,
                  style: TextStyle(
                    fontSize: 11,
                    letterSpacing: 0.6,
                    color: Colors.black.withValues(alpha: 0.4),
                    fontFeatures: const [FontFeature.tabularFigures()],
                  ),
                ),
              ),
              if (booking.canCancel && !showActions)
                TextButton.icon(
                  onPressed: onCancel,
                  icon: const Icon(Icons.close, size: 16),
                  label: const Text('Cancel'),
                  style: TextButton.styleFrom(
                    foregroundColor: const Color(0xFF9B2C2C),
                    visualDensity: VisualDensity.compact,
                  ),
                ),
            ],
          ),
          if (showActions && booking.isActive) ...[
            const SizedBox(height: 4),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                if (booking.isPending)
                  _action(
                    'Confirm',
                    Icons.check_circle_outline,
                    brandNavy,
                    () => onStatus?.call('confirmed'),
                  ),
                if (booking.isConfirmed)
                  _action(
                    'Mark completed',
                    Icons.task_alt,
                    const Color(0xFF17703A),
                    () => onStatus?.call('completed'),
                  ),
                _action(
                  'Cancel',
                  Icons.close,
                  const Color(0xFF9B2C2C),
                  () => onStatus?.call('cancelled'),
                  outlined: true,
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _iconRow(IconData icon, String text) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 5),
      child: Row(
        children: [
          Icon(icon, size: 15, color: const Color(0xFF8A8F98)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              text,
              style: const TextStyle(fontSize: 12.5, color: Color(0xFF4B5563)),
            ),
          ),
        ],
      ),
    );
  }

  Widget _action(
    String label,
    IconData icon,
    Color color,
    VoidCallback onTap, {
    bool outlined = false,
  }) {
    if (outlined) {
      return OutlinedButton.icon(
        onPressed: onTap,
        icon: Icon(icon, size: 16),
        label: Text(label),
        style: OutlinedButton.styleFrom(
          foregroundColor: color,
          side: BorderSide(color: color.withValues(alpha: 0.35)),
          minimumSize: const Size(0, 38),
          visualDensity: VisualDensity.compact,
          textStyle: const TextStyle(
            fontSize: 12.5,
            fontWeight: FontWeight.w600,
          ),
        ),
      );
    }
    return FilledButton.icon(
      onPressed: onTap,
      icon: Icon(icon, size: 16),
      label: Text(label),
      style: FilledButton.styleFrom(
        backgroundColor: color,
        minimumSize: const Size(0, 38),
        visualDensity: VisualDensity.compact,
        textStyle: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
      ),
    );
  }
}
