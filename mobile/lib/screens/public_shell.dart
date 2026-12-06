import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../widgets/ui.dart';
import 'contact_screen.dart';
import 'login_screen.dart';
import 'public_home_screen.dart';
import 'public_services_screen.dart';

class PublicShell extends StatefulWidget {
  const PublicShell({super.key});

  @override
  State<PublicShell> createState() => _PublicShellState();
}

class _PublicShellState extends State<PublicShell> {
  int _index = 0;
  String? _contactService;
  String _contactSource = 'contact';

  void _showContact({String? service, String source = 'contact'}) {
    setState(() {
      _contactService = service;
      _contactSource = source;
      _index = 2;
    });
  }

  void _select(int index) {
    setState(() => _index = index);
  }

  @override
  Widget build(BuildContext context) {
    final site = SessionScope.of(context).site;
    final pages = <Widget>[
      PublicHomeScreen(
        onServices: () => _select(1),
        onContact: () => _showContact(source: 'home'),
        onSignIn: () => _select(3),
      ),
      PublicServicesScreen(
        onRequestQuote: (service) =>
            _showContact(service: service, source: 'service'),
      ),
      ContactScreen(
        key: ValueKey('$_contactSource-$_contactService'),
        source: _contactSource,
        initialService: _contactService,
      ),
      const LoginScreen(),
    ];

    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            CompanyMark(site: site, size: 38),
            const SizedBox(width: 11),
            Flexible(
              child: Text(
                site?.businessName ?? 'NOVENTIQ Technologies',
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
            ),
          ],
        ),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(1),
          child: Container(
            height: 1,
            color: Theme.of(context).colorScheme.outlineVariant,
          ),
        ),
      ),
      body: IndexedStack(index: _index, children: pages),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: _select,
        labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.design_services_outlined),
            selectedIcon: Icon(Icons.design_services),
            label: 'Services',
          ),
          NavigationDestination(
            icon: Icon(Icons.chat_bubble_outline),
            selectedIcon: Icon(Icons.chat_bubble),
            label: 'Contact',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Sign in',
          ),
        ],
      ),
    );
  }
}
