import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/api_client.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';

class ContactScreen extends StatefulWidget {
  const ContactScreen({super.key, required this.source, this.initialService});

  final String source;
  final String? initialService;

  @override
  State<ContactScreen> createState() => _ContactScreenState();
}

class _ContactScreenState extends State<ContactScreen> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _email = TextEditingController();
  final _phone = TextEditingController();
  final _service = TextEditingController();
  final _message = TextEditingController();
  bool _busy = false;
  bool _sent = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _service.text = widget.initialService ?? '';
  }

  @override
  void dispose() {
    _name.dispose();
    _email.dispose();
    _phone.dispose();
    _service.dispose();
    _message.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    FocusScope.of(context).unfocus();
    setState(() {
      _busy = true;
      _error = null;
    });

    try {
      await SessionScope.of(context).api.post(
        '/enquiries/',
        body: {
          'name': _name.text.trim(),
          'email': _email.text.trim(),
          'phone': _phone.text.trim(),
          'service': _service.text.trim(),
          'message': _message.text.trim(),
          'source': widget.source,
        },
      );
      if (mounted) setState(() => _sent = true);
    } on ApiException catch (error) {
      if (mounted) setState(() => _error = error.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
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
            message: session.siteError ?? 'Contact details are unavailable.',
            onRetry: session.refreshSite,
          ),
        ),
      );
    }

    return ListView(
      padding: const EdgeInsets.fromLTRB(18, 22, 18, 32),
      children: [
        const ScreenHeader(
          eyebrow: 'Contact',
          title: "Let's talk about your project.",
          subtitle: "Tell us what you're trying to build or fix. Send a message, chat on WhatsApp, or visit us — we'll come back with a clear answer.",
        ),
        const SizedBox(height: 18),
        _ContactLinks(site: site),
        const SizedBox(height: 18),
        _EnquiryForm(
          formKey: _formKey,
          name: _name,
          email: _email,
          phone: _phone,
          service: _service,
          message: _message,
          busy: _busy,
          sent: _sent,
          error: _error,
          onSubmit: _submit,
        ),
        const SizedBox(height: 18),
        _BusinessDetails(site: site),
      ],
    );
  }
}

class _ContactLinks extends StatelessWidget {
  const _ContactLinks({required this.site});

  final PublicSite site;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    PublicContact? whatsapp;
    for (final contact in site.contacts) {
      if (contact.isWhatsAppLink) {
        whatsapp = contact;
        break;
      }
    }
    final whatsappLink = whatsapp?.link;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (whatsappLink != null)
          Card(
            color: const Color(0xFFEAF7EF),
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(Icons.chat, color: Color(0xFF167447), size: 23),
                  const SizedBox(height: 10),
                  const Text(
                    'Prefer WhatsApp?',
                    style: TextStyle(
                      color: Color(0xFF0F5132),
                      fontFamily: 'Sora',
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(height: 5),
                  const Text(
                    'Message us directly and keep the whole conversation in one place.',
                    style: TextStyle(
                      color: Color(0xFF256545),
                      fontSize: 13,
                      height: 1.4,
                    ),
                  ),
                  const SizedBox(height: 12),
                  OutlinedButton.icon(
                    onPressed: () => openExternalLink(context, whatsappLink),
                    icon: const Icon(Icons.chat_outlined),
                    label: const Text('Start a chat'),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: const Color(0xFF167447),
                    ),
                  ),
                ],
              ),
            ),
          ),
        if (site.contacts.isEmpty)
          const EmptyState(
            icon: Icons.contact_support_outlined,
            title: 'Contact details are being updated',
            message: 'Send us a message using the form below.',
          )
        else ...[
          const SizedBox(height: 12),
          for (final contact in site.contacts)
            Card(
              child: ListTile(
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
                trailing: const Icon(Icons.open_in_new, size: 18),
                onTap: () => openExternalLink(context, contact.link),
              ),
            ),
        ],
      ],
    );
  }
}

class _EnquiryForm extends StatelessWidget {
  const _EnquiryForm({
    required this.formKey,
    required this.name,
    required this.email,
    required this.phone,
    required this.service,
    required this.message,
    required this.busy,
    required this.sent,
    required this.error,
    required this.onSubmit,
  });

  final GlobalKey<FormState> formKey;
  final TextEditingController name;
  final TextEditingController email;
  final TextEditingController phone;
  final TextEditingController service;
  final TextEditingController message;
  final bool busy;
  final bool sent;
  final String? error;
  final VoidCallback onSubmit;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Form(
          key: formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Send us a message',
                style: TextStyle(
                  color: Theme.of(context).colorScheme.onSurface,
                  fontFamily: 'Sora',
                  fontSize: 19,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: 5),
              const Text(
                "Fill in the form and we'll reply as soon as possible.",
                style: TextStyle(color: brandMuted, fontSize: 13),
              ),
              if (sent) ...[
                const SizedBox(height: 14),
                const InfoBanner(
                  icon: Icons.check_circle_outline,
                  text: "Thanks — your message was received. We'll be in touch shortly.",
                ),
              ],
              if (error != null) ...[
                const SizedBox(height: 14),
                ErrorView(message: error!),
              ],
              const SizedBox(height: 18),
              TextFormField(
                controller: name,
                textCapitalization: TextCapitalization.words,
                autofillHints: const [AutofillHints.name],
                decoration: const InputDecoration(labelText: 'Name'),
                validator: (value) => (value == null || value.trim().isEmpty)
                    ? 'Enter your name'
                    : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: email,
                keyboardType: TextInputType.emailAddress,
                autofillHints: const [AutofillHints.email],
                decoration: const InputDecoration(labelText: 'Email'),
                validator: (value) {
                  final text = value?.trim() ?? '';
                  if (!RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(text)) {
                    return 'Enter a valid email address';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: phone,
                keyboardType: TextInputType.phone,
                autofillHints: const [AutofillHints.telephoneNumber],
                decoration: const InputDecoration(
                  labelText: 'Phone (optional)',
                ),
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: service,
                decoration: const InputDecoration(
                  labelText: 'Service (optional)',
                ),
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: message,
                minLines: 4,
                maxLines: 7,
                textCapitalization: TextCapitalization.sentences,
                decoration: const InputDecoration(labelText: 'Message'),
                validator: (value) => (value == null || value.trim().isEmpty)
                    ? 'Enter a message'
                    : null,
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: FilledButton(
                  onPressed: busy ? null : onSubmit,
                  child: busy
                      ? const SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            color: Colors.white,
                          ),
                        )
                      : const Text('Send message'),
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'We only use your details to reply to this enquiry.',
                style: TextStyle(color: brandMuted, fontSize: 11),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _BusinessDetails extends StatelessWidget {
  const _BusinessDetails({required this.site});

  final PublicSite site;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (site.locations.isNotEmpty) ...[
          ScreenHeader(eyebrow: 'Locations', title: 'Visit us'),
          const SizedBox(height: 10),
          for (final location in site.locations)
            Card(
              child: ListTile(
                leading: Icon(
                  Icons.location_on_outlined,
                  color: colors.primary,
                ),
                title: Text(
                  location.label.isNotEmpty
                      ? location.label
                      : location.singleLine,
                ),
                subtitle: location.label.isNotEmpty
                    ? Text(location.singleLine)
                    : null,
                trailing: location.mapsUrl.isNotEmpty
                    ? const Icon(Icons.map_outlined, size: 19)
                    : null,
                onTap: location.mapsUrl.isEmpty
                    ? null
                    : () => openExternalLink(context, location.mapsUrl),
              ),
            ),
        ],
        if (site.openingHours.isNotEmpty) ...[
          const SizedBox(height: 12),
          Card(
            color: colors.surfaceContainerLow,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(Icons.schedule_outlined, color: colors.primary),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Opening hours',
                          style: TextStyle(
                            color: colors.onSurface,
                            fontFamily: 'Sora',
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 5),
                        Text(
                          site.openingHours,
                          style: const TextStyle(
                            color: brandMuted,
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
        ],
        if (site.socialLinks.isNotEmpty) ...[
          const SizedBox(height: 18),
          const Text(
            'Follow us',
            style: TextStyle(fontFamily: 'Sora', fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            children: [
              for (final link in site.socialLinks)
                OutlinedButton(
                  onPressed: () => openExternalLink(context, link.url),
                  child: Text(link.label),
                ),
            ],
          ),
        ],
      ],
    );
  }
}
