/// Plain data models mirroring the Django REST API.
library;

double? _num(dynamic value) {
  if (value == null) return null;
  if (value is num) return value.toDouble();
  return double.tryParse(value.toString());
}

int _int(dynamic value) {
  if (value is int) return value;
  return int.tryParse('${value ?? 0}') ?? 0;
}

String _str(dynamic value) => value?.toString() ?? '';

/// Normalises DRF paginated (`{count, results}`) and plain list responses.
List<Map<String, dynamic>> resultsOf(dynamic data) {
  if (data is Map<String, dynamic> && data['results'] is List) {
    return (data['results'] as List)
        .whereType<Map<String, dynamic>>()
        .toList();
  }
  if (data is List) {
    return data.whereType<Map<String, dynamic>>().toList();
  }
  return const [];
}

DateTime _date(dynamic value) =>
    DateTime.tryParse(_str(value))?.toLocal() ?? DateTime.now();

class User {
  const User({
    required this.id,
    required this.username,
    required this.name,
    required this.role,
    required this.roleLabel,
    required this.email,
    required this.phone,
    required this.bio,
    this.avatar,
  });

  final int id;
  final String username;
  final String name;
  final String role;
  final String roleLabel;
  final String email;
  final String phone;
  final String bio;
  final String? avatar;

  bool get isOwner => role == 'owner';
  bool get isAgent => role == 'agent';
  bool get isClient => role == 'client';
  bool get canActAsAgent => role == 'owner' || role == 'agent';

  factory User.fromJson(Map<String, dynamic> json) => User(
        id: _int(json['id']),
        username: _str(json['username']),
        name: _str(json['name']).isEmpty
            ? _str(json['username'])
            : _str(json['name']),
        role: _str(json['role']),
        roleLabel: _str(json['role_label']),
        email: _str(json['email']),
        phone: _str(json['phone']),
        bio: _str(json['bio']),
        avatar: json['avatar'] as String?,
      );
}

class Service {
  const Service({
    required this.id,
    required this.title,
    required this.slug,
    required this.summary,
    required this.description,
    required this.icon,
    required this.durationMinutes,
    required this.agentCount,
    this.priceFrom,
    this.image,
  });

  final int id;
  final String title;
  final String slug;
  final String summary;
  final String description;
  final String icon;
  final int durationMinutes;
  final int agentCount;
  final double? priceFrom;
  final String? image;

  factory Service.fromJson(Map<String, dynamic> json) => Service(
        id: _int(json['id']),
        title: _str(json['title']),
        slug: _str(json['slug']),
        summary: _str(json['summary']),
        description: _str(json['description']),
        icon: _str(json['icon']),
        durationMinutes: _int(json['duration_minutes']),
        agentCount: _int(json['agent_count']),
        priceFrom: _num(json['price_from']),
        image: json['image'] as String?,
      );
}

class Agent {
  const Agent({
    required this.id,
    required this.name,
    required this.username,
    required this.bio,
    required this.serviceNames,
    this.avatar,
  });

  final int id;
  final String name;
  final String username;
  final String bio;
  final List<String> serviceNames;
  final String? avatar;

  factory Agent.fromJson(Map<String, dynamic> json) => Agent(
        id: _int(json['id']),
        name: _str(json['name']).isEmpty
            ? _str(json['username'])
            : _str(json['name']),
        username: _str(json['username']),
        bio: _str(json['bio']),
        serviceNames: (json['service_names'] as List<dynamic>? ?? const [])
            .map((e) => e.toString())
            .toList(),
        avatar: json['avatar'] as String?,
      );
}

class Booking {
  const Booking({
    required this.reference,
    required this.serviceName,
    required this.agentName,
    required this.clientName,
    required this.scheduledFor,
    required this.durationMinutes,
    required this.status,
    required this.statusLabel,
    required this.notes,
    required this.canCancel,
    this.serviceId,
    this.agentId,
    this.price,
  });

  final String reference;
  final int? serviceId;
  final String serviceName;
  final int? agentId;
  final String agentName;
  final String clientName;
  final DateTime scheduledFor;
  final int durationMinutes;
  final String status;
  final String statusLabel;
  final String notes;
  final bool canCancel;
  final double? price;

  bool get isPending => status == 'pending';
  bool get isConfirmed => status == 'confirmed';
  bool get isCompleted => status == 'completed';
  bool get isCancelled => status == 'cancelled';
  bool get isActive => isPending || isConfirmed;
  bool get isToday {
    final now = DateTime.now();
    return scheduledFor.year == now.year &&
        scheduledFor.month == now.month &&
        scheduledFor.day == now.day;
  }

  factory Booking.fromJson(Map<String, dynamic> json) => Booking(
        reference: _str(json['reference']),
        serviceId: json['service_id'] == null ? null : _int(json['service_id']),
        serviceName: _str(json['service_name']),
        agentId: json['agent_id'] == null ? null : _int(json['agent_id']),
        agentName: _str(json['agent_name']),
        clientName: _str(json['client_name']),
        scheduledFor: _date(json['scheduled_for']),
        durationMinutes: _int(json['duration_minutes']),
        status: _str(json['status']),
        statusLabel: _str(json['status_label']),
        notes: _str(json['notes']),
        canCancel: json['can_cancel'] == true,
        price: _num(json['price']),
      );
}

class Availability {
  const Availability({
    required this.id,
    required this.weekday,
    required this.weekdayLabel,
    required this.startTime,
    required this.endTime,
    required this.isActive,
  });

  final int id;
  final int weekday;
  final String weekdayLabel;
  final String startTime;
  final String endTime;
  final bool isActive;

  String get window =>
      '${startTime.substring(0, 5)} – ${endTime.substring(0, 5)}';

  factory Availability.fromJson(Map<String, dynamic> json) => Availability(
        id: _int(json['id']),
        weekday: _int(json['weekday']),
        weekdayLabel: _str(json['weekday_label']),
        startTime: _str(json['start_time']),
        endTime: _str(json['end_time']),
        isActive: json['is_active'] != false,
      );
}

class TimeOff {
  const TimeOff({
    required this.id,
    required this.startDate,
    required this.endDate,
    required this.reason,
  });

  final int id;
  final String startDate;
  final String endDate;
  final String reason;

  factory TimeOff.fromJson(Map<String, dynamic> json) => TimeOff(
        id: _int(json['id']),
        startDate: _str(json['start_date']),
        endDate: _str(json['end_date']),
        reason: _str(json['reason']),
      );
}

class Activity {
  const Activity({
    required this.id,
    required this.kind,
    required this.kindLabel,
    required this.message,
    required this.createdAt,
    this.bookingReference,
  });

  final int id;
  final String kind;
  final String kindLabel;
  final String message;
  final DateTime createdAt;
  final String? bookingReference;

  factory Activity.fromJson(Map<String, dynamic> json) => Activity(
        id: _int(json['id']),
        kind: _str(json['kind']),
        kindLabel: _str(json['kind_label']),
        message: _str(json['message']),
        createdAt: _date(json['created_at']),
        bookingReference: json['booking_reference'] as String?,
      );
}
