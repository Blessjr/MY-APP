import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../core/theme.dart';
import '../models/models.dart';
import '../widgets/ui.dart';
import 'activity_screen.dart';
import 'agent_home_screen.dart';
import 'book_screen.dart';
import 'bookings_screen.dart';
import 'profile_screen.dart';
import 'schedule_screen.dart';
import 'services_screen.dart';

class HomeShell extends StatefulWidget {
  const HomeShell({super.key});

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> {
  int _index = 0;
  Service? _preselected;

  void _goToBook(Service service) {
    setState(() {
      _preselected = service;
      _index = 1;
    });
  }

  void _goToBookings() {
    setState(() {
      _preselected = null;
      _index = 2;
    });
  }

  @override
  Widget build(BuildContext context) {
    final session = SessionScope.of(context);
    final user = session.user!;

    final screens = session.isStaff
        ? <Widget>[
            const AgentHomeScreen(),
            const BookingsScreen(staffView: true),
            const ScheduleScreen(),
            const ActivityScreen(),
            const ProfileScreen(),
          ]
        : <Widget>[
            ServicesScreen(onBook: _goToBook),
            BookScreen(initialService: _preselected, onBooked: _goToBookings),
            const BookingsScreen(),
            const ProfileScreen(),
          ];

    final destinations = session.isStaff
        ? const [
            NavigationDestination(
              icon: Icon(Icons.today_outlined),
              selectedIcon: Icon(Icons.today),
              label: 'Today',
            ),
            NavigationDestination(
              icon: Icon(Icons.event_note_outlined),
              selectedIcon: Icon(Icons.event_note),
              label: 'Bookings',
            ),
            NavigationDestination(
              icon: Icon(Icons.calendar_month_outlined),
              selectedIcon: Icon(Icons.calendar_month),
              label: 'Schedule',
            ),
            NavigationDestination(
              icon: Icon(Icons.history_outlined),
              selectedIcon: Icon(Icons.history),
              label: 'Activity',
            ),
            NavigationDestination(
              icon: Icon(Icons.person_outline),
              selectedIcon: Icon(Icons.person),
              label: 'Profile',
            ),
          ]
        : const [
            NavigationDestination(
              icon: Icon(Icons.design_services_outlined),
              selectedIcon: Icon(Icons.design_services),
              label: 'Services',
            ),
            NavigationDestination(
              icon: Icon(Icons.add_circle_outline),
              selectedIcon: Icon(Icons.add_circle),
              label: 'Book',
            ),
            NavigationDestination(
              icon: Icon(Icons.event_note_outlined),
              selectedIcon: Icon(Icons.event_note),
              label: 'Bookings',
            ),
            NavigationDestination(
              icon: Icon(Icons.person_outline),
              selectedIcon: Icon(Icons.person),
              label: 'Profile',
            ),
          ];

    final index = _index.clamp(0, screens.length - 1);

    return Scaffold(
      appBar: AppBar(
        title: const Row(
          children: [
            BrandMark(size: 36),
            SizedBox(width: 11),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  'NOVENTIQ',
                  style: TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 0.4,
                  ),
                ),
                SizedBox(height: 2),
                Text(
                  'TECHNOLOGIES',
                  style: TextStyle(
                    color: Color(0xFF667085),
                    fontSize: 9,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.6,
                  ),
                ),
              ],
            ),
          ],
        ),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(1),
          child: Container(height: 1, color: brandLine),
        ),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16, left: 8),
            child: Center(
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 11,
                  vertical: 7,
                ),
                decoration: BoxDecoration(
                  color: const Color(0xFFFBF6EB),
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(color: const Color(0xFFEAD9B4)),
                ),
                child: Text(
                  user.roleLabel,
                  style: const TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 0.5,
                    color: brandGoldDark,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
      body: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: screens[index],
        ),
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: index,
        onDestinationSelected: (value) => setState(() => _index = value),
        labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
        destinations: destinations,
      ),
    );
  }
}
