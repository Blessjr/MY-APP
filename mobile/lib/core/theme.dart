import 'package:material_ui/material_ui.dart';

import '../models/models.dart';

const brandNavy = Color(0xFF0A1F44);
const brandGold = Color(0xFFC8963E);
const brandGoldDark = Color(0xFF8A6420);
const brandSurface = Color(0xFFF7F4EE);
const brandInk = Color(0xFF0F1420);
const brandMuted = Color(0xFF667085);
const brandLine = Color(0xFFE7E2D9);

Color _siteColor(String? value, Color fallback) {
  if (value == null) return fallback;
  return Color(0xFF000000 | int.parse(value.substring(1), radix: 16));
}

ThemeData buildAppTheme({PublicSite? site}) {
  final primary = _siteColor(site?.primaryColor, brandNavy);
  final accent = _siteColor(site?.accentColor, brandGold);
  final surface = _siteColor(site?.surfaceColor, brandSurface);
  final ink = _siteColor(site?.textColor, brandInk);
  final accentStrong = Color.lerp(accent, Colors.black, 0.38)!;
  final line = Color.lerp(surface, ink, 0.08)!;
  final scheme = ColorScheme.fromSeed(seedColor: primary).copyWith(
    primary: primary,
    onPrimary: Colors.white,
    secondary: accent,
    onSecondary: primary,
    surface: Colors.white,
    onSurface: ink,
    surfaceContainer: Color.lerp(surface, Colors.white, 0.4)!,
    surfaceContainerLowest: Colors.white,
    surfaceContainerLow: surface,
    outline: line,
    outlineVariant: line,
  );

  final base = ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: surface,
  );

  final textTheme = base.textTheme
      .apply(bodyColor: ink, displayColor: ink)
      .copyWith(
        displayLarge: base.textTheme.displayLarge?.copyWith(fontFamily: 'Sora'),
        displayMedium: base.textTheme.displayMedium?.copyWith(
          fontFamily: 'Sora',
        ),
        displaySmall: base.textTheme.displaySmall?.copyWith(fontFamily: 'Sora'),
        headlineLarge: base.textTheme.headlineLarge?.copyWith(
          fontFamily: 'Sora',
        ),
        headlineMedium: base.textTheme.headlineMedium?.copyWith(
          fontFamily: 'Sora',
        ),
        headlineSmall: base.textTheme.headlineSmall?.copyWith(
          fontFamily: 'Sora',
        ),
        titleLarge: base.textTheme.titleLarge?.copyWith(fontFamily: 'Sora'),
        titleMedium: base.textTheme.titleMedium?.copyWith(fontFamily: 'Sora'),
        titleSmall: base.textTheme.titleSmall?.copyWith(fontFamily: 'Sora'),
      );

  return base.copyWith(
    textTheme: textTheme,
    appBarTheme: AppBarTheme(
      backgroundColor: Colors.white,
      foregroundColor: ink,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      centerTitle: false,
      toolbarHeight: 68,
      titleTextStyle: TextStyle(
        fontFamily: 'Sora',
        color: ink,
        fontSize: 16,
        fontWeight: FontWeight.w700,
        letterSpacing: -0.3,
      ),
    ),
    cardTheme: CardThemeData(
      color: Colors.white,
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: scheme.outlineVariant),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: primary,
        foregroundColor: Colors.white,
        minimumSize: const Size(0, 52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        textStyle: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: primary,
        minimumSize: const Size(0, 52),
        side: BorderSide(color: scheme.outlineVariant),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        textStyle: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(foregroundColor: accentStrong),
    ),
    iconButtonTheme: IconButtonThemeData(
      style: IconButton.styleFrom(
        foregroundColor: primary,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 15),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: scheme.outlineVariant),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: scheme.outlineVariant),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: primary, width: 1.5),
      ),
      errorBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: scheme.error),
      ),
      labelStyle: const TextStyle(color: brandMuted),
      hintStyle: const TextStyle(color: Color(0xFF98A2B3)),
      prefixIconColor: brandMuted,
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      height: 72,
      indicatorColor: accent.withValues(alpha: 0.16),
      labelTextStyle: WidgetStateProperty.resolveWith(
        (states) => TextStyle(
          fontSize: 11,
          fontWeight: states.contains(WidgetState.selected)
              ? FontWeight.w700
              : FontWeight.w500,
          color: states.contains(WidgetState.selected)
              ? primary
              : const Color(0xFF6B7280),
        ),
      ),
      iconTheme: WidgetStateProperty.resolveWith(
        (states) => IconThemeData(
          size: 22,
          color: states.contains(WidgetState.selected)
              ? primary
              : const Color(0xFF6B7280),
        ),
      ),
    ),
    snackBarTheme: SnackBarThemeData(
      behavior: SnackBarBehavior.floating,
      backgroundColor: primary,
      contentTextStyle: const TextStyle(color: Colors.white),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
    dialogTheme: DialogThemeData(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      titleTextStyle: const TextStyle(
        color: brandInk,
        fontSize: 20,
        fontWeight: FontWeight.w800,
      ),
      contentTextStyle: const TextStyle(color: brandMuted, height: 1.45),
    ),
    bottomSheetTheme: const BottomSheetThemeData(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      showDragHandle: true,
    ),
    dividerTheme: DividerThemeData(color: scheme.outlineVariant, space: 1),
  );
}
