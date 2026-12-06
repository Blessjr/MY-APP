import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/models.dart';
import 'api_client.dart';

/// App-wide authentication and profile state.
class Session extends ChangeNotifier {
  Session({required this.api, required this.prefs}) {
    api.onTokens = _persistTokens;
    api.onUnauthorized = () {
      _clearLocal();
      notifyListeners();
    };
  }

  final ApiClient api;
  final SharedPreferences prefs;

  static const _kAccess = 'noventiq.access';
  static const _kRefresh = 'noventiq.refresh';

  User? user;
  PublicSite? site;
  bool ready = false;
  bool siteLoading = false;
  String? siteError;

  bool get isSignedIn => user != null;
  bool get isStaff => user?.canActAsAgent ?? false;
  bool get isOwner => user?.isOwner ?? false;

  Future<void> restore() async {
    unawaited(refreshSite());
    api.accessToken = prefs.getString(_kAccess);
    api.refreshToken = prefs.getString(_kRefresh);

    if (api.accessToken != null) {
      try {
        final data = await api.get('/me/');
        user = User.fromJson(data as Map<String, dynamic>);
      } on ApiException catch (error) {
        if (error.statusCode == 401 || error.statusCode == 0) {
          // Do not keep a session that could not be validated.
          await _clearLocal();
        }
      }
    }
    ready = true;
    notifyListeners();
  }

  Future<void> refreshSite() async {
    if (siteLoading) return;
    siteLoading = true;
    siteError = null;
    notifyListeners();

    try {
      final data = await api.get('/site/');
      if (data is! Map<String, dynamic>) {
        throw const FormatException('The public site response is invalid.');
      }
      site = PublicSite.fromJson(data);
    } on ApiException catch (error) {
      site = null;
      siteError = error.message;
    } on FormatException catch (error) {
      site = null;
      siteError = error.message;
    } finally {
      siteLoading = false;
      notifyListeners();
    }
  }

  Future<void> login({
    required String username,
    required String password,
  }) async {
    final data = await api.post(
      '/auth/token/',
      body: {'username': username.trim(), 'password': password},
    ) as Map<String, dynamic>;

    api.accessToken = data['access'] as String;
    api.refreshToken = data['refresh'] as String;
    await _persistTokens(api.accessToken!, api.refreshToken!);

    final me = await api.get('/me/');
    user = User.fromJson(me as Map<String, dynamic>);
    notifyListeners();
  }

  Future<void> register({
    required String username,
    required String firstName,
    required String lastName,
    required String email,
    required String phone,
    required String password,
    required String password2,
  }) async {
    await api.post(
      '/auth/register/',
      body: {
        'username': username.trim(),
        'first_name': firstName.trim(),
        'last_name': lastName.trim(),
        'email': email.trim(),
        'phone': phone.trim(),
        'password': password,
        'password2': password2,
      },
    );
    await login(username: username, password: password);
  }

  Future<void> updateProfile({
    required String firstName,
    required String lastName,
    required String email,
    required String phone,
    String? bio,
  }) async {
    final data = await api.patch(
      '/me/',
      body: {
        'first_name': firstName.trim(),
        'last_name': lastName.trim(),
        'email': email.trim(),
        'phone': phone.trim(),
        if (bio != null) 'bio': bio.trim(),
      },
    );
    user = User.fromJson(data as Map<String, dynamic>);
    notifyListeners();
  }

  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
    required String confirmPassword,
  }) async {
    await api.post(
      '/auth/password/',
      body: {
        'old_password': currentPassword,
        'new_password1': newPassword,
        'new_password2': confirmPassword,
      },
    );
  }

  Future<void> logout() async {
    await _clearLocal();
    notifyListeners();
  }

  Future<void> _persistTokens(String access, String refresh) async {
    await prefs.setString(_kAccess, access);
    await prefs.setString(_kRefresh, refresh);
  }

  Future<void> _clearLocal() async {
    api.accessToken = null;
    api.refreshToken = null;
    user = null;
    await prefs.remove(_kAccess);
    await prefs.remove(_kRefresh);
  }
}
