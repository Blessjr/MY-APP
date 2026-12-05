# NOVENTIQ mobile

Flutter client for NOVENTIQ Technologies. It talks to the Django REST API in the
parent project (`/api/`).

## Features

- Client self-registration and JWT sign-in with automatic token refresh.
- Service list, agent-by-service, live slot picker, booking and cancellation.
- Agent home with today's appointments, upcoming work and status updates.
- Agent weekly working hours, time off and a private activity log.
- Shared profile screen; owners can use the app in agent mode.

Owner reports and agent management stay in the Django web dashboard.

## Android setup on Windows

The Android SDK is installed per machine and is not part of this repository.
Install Android Studio, then use **SDK Manager** to install the Android SDK
Platform, Platform-Tools, and Command-line Tools. For the default SDK location,
configure Flutter and accept the Android licenses in PowerShell:

```powershell
flutter config --android-sdk "$env:LOCALAPPDATA\Android\Sdk"
flutter doctor --android-licenses
flutter doctor
```

If the SDK is installed elsewhere, replace that path with its actual location.
`mobile/android/local.properties` is machine-specific and ignored by Git; do not
commit a developer's SDK path. Once `flutter doctor` reports the Android
toolchain ready, start an emulator or connect a device with USB debugging and
run `flutter devices` to find its device ID.

## Run

Start the Django server from the parent directory first:

```powershell
..\.venv\Scripts\python.exe manage.py runserver
```

Then, from `mobile/`:

```powershell
flutter pub get
flutter run -d chrome --web-port 3000 `
  --dart-define=API_BASE=http://127.0.0.1:8000/api
```

For an Android emulator use `http://10.0.2.2:8000/api`. For a physical phone use
the computer's LAN address and add that host to `DJANGO_ALLOWED_HOSTS`.

The dependency lock has been refreshed. Any remaining `flutter pub outdated`
notices are for transitive packages constrained by the current dependency
graph; they do not prevent running or building the app. Avoid forcing them with
dependency overrides.

## Checks

```powershell
flutter analyze
flutter test
flutter build web --dart-define=API_BASE=http://127.0.0.1:8000/api
```

The generated `build/` directory is disposable output.
