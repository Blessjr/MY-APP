import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

/// Thrown for every failed API call, with a human-readable [message].
class ApiException implements Exception {
  ApiException(this.statusCode, this.message);

  final int statusCode;
  final String message;

  @override
  String toString() => message;
}

/// Thin JSON client for the NOVENTIQ REST API.
///
/// Handles bearer tokens and refreshes them once on a 401. Token persistence
/// is delegated to callbacks so this class has no storage dependency.
class ApiClient {
  ApiClient({
    required this.baseUrl,
    http.Client? client,
    this.onTokens,
    this.onUnauthorized,
  }) : _client = client ?? http.Client();

  final String baseUrl;
  final http.Client _client;
  void Function(String access, String refresh)? onTokens;
  void Function()? onUnauthorized;

  String? accessToken;
  String? refreshToken;

  Map<String, String> get _headers => {
    'Accept': 'application/json',
    if (accessToken != null) 'Authorization': 'Bearer $accessToken',
  };

  Future<dynamic> get(String path, {Map<String, String>? query}) =>
      _send('GET', path, query: query);

  Future<dynamic> post(String path, {Object? body}) =>
      _send('POST', path, body: body);

  Future<dynamic> patch(String path, {Object? body}) =>
      _send('PATCH', path, body: body);

  Future<dynamic> delete(String path) => _send('DELETE', path);

  Future<dynamic> _send(
    String method,
    String path, {
    Map<String, String>? query,
    Object? body,
    bool allowRefresh = true,
  }) async {
    var uri = Uri.parse('$baseUrl$path');
    if (query != null && query.isNotEmpty) {
      uri = uri.replace(queryParameters: query);
    }

    http.Response response;
    try {
      final request = http.Request(method, uri)
        ..headers.addAll(_headers)
        ..headers['Content-Type'] = 'application/json';
      if (body != null) request.body = jsonEncode(body);

      final streamed = await _client
          .send(request)
          .timeout(const Duration(seconds: 25));
      response = await http.Response.fromStream(streamed);
    } on TimeoutException {
      throw ApiException(0, 'The server took too long to respond.');
    } catch (_) {
      throw ApiException(
        0,
        'Could not reach the server at $baseUrl.\n'
        'Start the Django server and check the API base URL.',
      );
    }

    if (response.statusCode == 401 &&
        allowRefresh &&
        refreshToken != null &&
        path != '/auth/token/refresh/') {
      final refreshed = await _refresh();
      if (refreshed) {
        return _send(
          method,
          path,
          query: query,
          body: body,
          allowRefresh: false,
        );
      }
      onUnauthorized?.call();
    }

    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (response.body.isEmpty) return null;
      try {
        return jsonDecode(response.body);
      } on FormatException {
        return response.body;
      }
    }

    throw ApiException(response.statusCode, _errorMessage(response));
  }

  Future<bool> _refresh() async {
    try {
      final response = await _client
          .post(
            Uri.parse('$baseUrl/auth/token/refresh/'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'refresh': refreshToken}),
          )
          .timeout(const Duration(seconds: 15));

      if (response.statusCode != 200) return false;
      final data = jsonDecode(response.body) as Map<String, dynamic>;
      final access = data['access'] as String?;
      if (access == null) return false;

      accessToken = access;
      final rotated = data['refresh'] as String?;
      if (rotated != null) refreshToken = rotated;
      onTokens?.call(accessToken!, refreshToken!);
      return true;
    } catch (_) {
      return false;
    }
  }

  String _errorMessage(http.Response response) {
    try {
      final data = jsonDecode(response.body);
      if (data is Map) {
        final detail = data['detail'];
        if (detail is String && detail.isNotEmpty) return detail;

        final parts = <String>[];
        data.forEach((key, value) {
          final text = _flatten(value);
          if (text.isEmpty) return;
          parts.add(key == 'non_field_errors' ? text : '$key: $text');
        });
        if (parts.isNotEmpty) return parts.join('\n');
      }
      if (data is List) {
        final text = _flatten(data);
        if (text.isNotEmpty) return text;
      }
    } on FormatException {
      // Fall through to the generic message.
    }
    if (response.statusCode == 401) return 'Please sign in again.';
    if (response.statusCode == 403) {
      return 'You do not have access to that action.';
    }
    return 'Request failed (${response.statusCode}).';
  }

  String _flatten(dynamic value) {
    if (value is String) return value;
    if (value is List) {
      return value.map(_flatten).where((e) => e.isNotEmpty).join(' ');
    }
    if (value is Map) {
      return value.values.map(_flatten).where((e) => e.isNotEmpty).join(' ');
    }
    return value?.toString() ?? '';
  }
}
