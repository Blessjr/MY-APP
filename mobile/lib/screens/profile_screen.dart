import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';
import 'change_password_screen.dart';
import 'edit_profile_screen.dart';

class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  Future<void> _signOut(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Sign out?'),
        content: const Text('You will need your password to sign in again.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Stay'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Sign out'),
          ),
        ],
      ),
    );
    if (confirmed != true || !context.mounted) return;
    await SessionScope.of(context).logout();
  }

  void _open(BuildContext context, Widget screen) {
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => screen));
  }

  @override
  Widget build(BuildContext context) {
    final session = SessionScope.of(context);
    final user = session.user!;
    final colors = Theme.of(context).colorScheme;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
      children: [
        const ScreenHeader(
          eyebrow: 'Account',
          title: 'Profile',
          subtitle: 'Your NOVENTIQ account details, security and support.',
        ),
        const SizedBox(height: 18),
        _IdentityCard(user: user),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: FilledButton.icon(
                onPressed: () => _open(context, EditProfileScreen(user: user)),
                icon: const Icon(Icons.edit_outlined, size: 18),
                label: const Text('Edit profile'),
                style: FilledButton.styleFrom(minimumSize: const Size(0, 46)),
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: OutlinedButton.icon(
                onPressed: () => _open(context, const ChangePasswordScreen()),
                icon: const Icon(Icons.lock_outline, size: 18),
                label: const Text('Password'),
                style: OutlinedButton.styleFrom(minimumSize: const Size(0, 46)),
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        _Panel(
          children: [
            _Row(
              icon: Icons.badge_outlined,
              label: 'Account type',
              value: user.roleLabel,
            ),
            _Row(
              icon: Icons.mail_outline,
              label: 'Email',
              value: user.email.isEmpty ? 'Not set' : user.email,
              onTap: user.email.isEmpty
                  ? null
                  : () => openExternalLink(context, 'mailto:${user.email}'),
            ),
            _Row(
              icon: Icons.chat_outlined,
              iconColor: const Color(0xFF167447),
              label: user.phone.isEmpty ? 'Phone' : 'Phone / WhatsApp',
              value: user.phone.isEmpty ? 'Add a number' : user.phone,
              trailing: user.phone.isEmpty
                  ? null
                  : Text(
                      'Chat',
                      style: TextStyle(
                        color: colors.primary,
                        fontSize: 12,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
              onTap: user.whatsappHref.isEmpty
                  ? null
                  : () => openExternalLink(context, user.whatsappHref),
            ),
          ],
        ),
        if (user.isOwner) ...[
          const SizedBox(height: 14),
          const InfoBanner(
            text:
                'You are signed in as the owner. Agent management and '
                'business reports are available in the web dashboard.',
          ),
        ],
        const SizedBox(height: 16),
        _SupportCard(site: session.site),
        const SizedBox(height: 22),
        OutlinedButton.icon(
          onPressed: () => _signOut(context),
          icon: const Icon(Icons.logout, size: 18),
          label: const Text('Sign out'),
          style: OutlinedButton.styleFrom(
            foregroundColor: const Color(0xFF9B2C2C),
            side: const BorderSide(color: Color(0xFFE3A9A2)),
          ),
        ),
        const SizedBox(height: 22),
        const Center(
          child: Text(
            'NOVENTIQ Technologies — Innovation. Precision. Excellence.',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 11, color: Color(0xFF8A8F98)),
          ),
        ),
      ],
    );
  }
}

class _IdentityCard extends StatelessWidget {
  const _IdentityCard({required this.user});

  final User user;

  @override
  Widget build(BuildContext context) {
    final avatar = user.avatar;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [brandNavy, Color(0xFF14315F)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(20),
        boxShadow: [
          BoxShadow(
            color: brandNavy.withValues(alpha: 0.14),
            blurRadius: 22,
            offset: const Offset(0, 10),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                height: 58,
                width: 58,
                clipBehavior: Clip.antiAlias,
                decoration: BoxDecoration(
                  color: Colors.white.withValues(alpha: 0.12),
                  borderRadius: BorderRadius.circular(18),
                  border: Border.all(color: brandGold.withValues(alpha: 0.5)),
                ),
                alignment: Alignment.center,
                child: avatar == null
                    ? Text(
                        user.initials.isEmpty ? 'N' : user.initials,
                        style: const TextStyle(
                          color: brandGold,
                          fontSize: 20,
                          fontWeight: FontWeight.w800,
                        ),
                      )
                    : Image.network(
                        avatar,
                        width: 58,
                        height: 58,
                        fit: BoxFit.cover,
                        errorBuilder: (context, error, stackTrace) => Text(
                          user.initials.isEmpty ? 'N' : user.initials,
                          style: const TextStyle(
                            color: brandGold,
                            fontSize: 20,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      user.name,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 19,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      '@${user.username}',
                      style: const TextStyle(
                        color: Colors.white70,
                        fontSize: 12.5,
                      ),
                    ),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 5,
                ),
                decoration: BoxDecoration(
                  color: brandGold.withValues(alpha: 0.18),
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(color: brandGold.withValues(alpha: 0.5)),
                ),
                child: Text(
                  user.roleLabel.toUpperCase(),
                  style: const TextStyle(
                    color: brandGold,
                    fontSize: 10,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 0.8,
                  ),
                ),
              ),
            ],
          ),
          if (user.bio.trim().isNotEmpty) ...[
            const SizedBox(height: 16),
            Text(
              user.bio,
              style: const TextStyle(
                color: Colors.white70,
                fontSize: 12.5,
                height: 1.45,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _SupportCard extends StatelessWidget {
  const _SupportCard({required this.site});

  final PublicSite? site;

  @override
  Widget build(BuildContext context) {
    PublicContact? whatsapp;
    for (final contact in site?.contacts ?? const <PublicContact>[]) {
      if (contact.isWhatsAppLink) {
        whatsapp = contact;
        break;
      }
    }

    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: const Color(0xFFEAF7EF),
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: const Color(0xFFCBE8D6)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.support_agent, color: Color(0xFF167447), size: 20),
              SizedBox(width: 8),
              Text(
                'Need a hand?',
                style: TextStyle(
                  color: Color(0xFF0F5132),
                  fontSize: 14,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          const Text(
            'Our team can help with bookings, account questions or a change '
            'you cannot make yourself.',
            style: TextStyle(
              color: Color(0xFF256545),
              fontSize: 12.5,
              height: 1.45,
            ),
          ),
          if (whatsapp?.link.isNotEmpty == true) ...[
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: () => openExternalLink(context, whatsapp!.link),
              icon: const Icon(Icons.chat_outlined, size: 18),
              label: const Text('Chat on WhatsApp'),
              style: OutlinedButton.styleFrom(
                foregroundColor: const Color(0xFF167447),
                side: const BorderSide(color: Color(0xFF9FD3B4)),
                minimumSize: const Size(0, 44),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _Panel extends StatelessWidget {
  const _Panel({required this.children});

  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
      ),
      child: Column(
        children: [
          for (var i = 0; i < children.length; i++) ...[
            if (i > 0) const Divider(height: 1),
            children[i],
          ],
        ],
      ),
    );
  }
}

class _Row extends StatelessWidget {
  const _Row({
    required this.icon,
    required this.label,
    required this.value,
    this.iconColor,
    this.trailing,
    this.onTap,
  });

  final IconData icon;
  final String label;
  final String value;
  final Color? iconColor;
  final Widget? trailing;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      dense: true,
      leading: Icon(icon, size: 20, color: iconColor ?? brandGoldDark),
      title: Text(
        label,
        style: const TextStyle(fontSize: 12, color: Color(0xFF6B7280)),
      ),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 200),
            child: Text(
              value,
              textAlign: TextAlign.right,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
            ),
          ),
          if (trailing != null) ...[const SizedBox(width: 6), trailing!],
        ],
      ),
      onTap: onTap,
    );
  }
}
