import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'neon_colors.dart';

TextTheme _buildTextTheme(TextTheme base, Color onSurface) {
  final body = GoogleFonts.manropeTextTheme(
    base,
  ).apply(bodyColor: onSurface, displayColor: onSurface);
  final display = GoogleFonts.fraunces(
    color: onSurface,
    fontWeight: FontWeight.w500,
    letterSpacing: -0.5,
  );

  return body.copyWith(
    displayLarge: display.copyWith(fontSize: 40, height: 1.05),
    displayMedium: display.copyWith(fontSize: 32, height: 1.1),
    displaySmall: display.copyWith(fontSize: 26, height: 1.15),
    headlineMedium: display.copyWith(
      fontSize: 22,
      height: 1.2,
      fontWeight: FontWeight.w600,
    ),
    headlineSmall: display.copyWith(
      fontSize: 18,
      height: 1.25,
      fontWeight: FontWeight.w600,
    ),
    titleLarge: body.titleLarge?.copyWith(
      fontWeight: FontWeight.w700,
      letterSpacing: -0.2,
    ),
    titleMedium: body.titleMedium?.copyWith(
      fontWeight: FontWeight.w700,
      letterSpacing: -0.1,
    ),
    bodyLarge: body.bodyLarge?.copyWith(height: 1.5, letterSpacing: 0.05),
    bodyMedium: body.bodyMedium?.copyWith(height: 1.5, letterSpacing: 0.05),
    labelLarge: body.labelLarge?.copyWith(
      fontWeight: FontWeight.w600,
      letterSpacing: 0.4,
    ),
  );
}

ThemeData neonLightTheme(BuildContext ctx) {
  final base = ThemeData.light(useMaterial3: true);
  const on = kOnSurfaceLight;
  final hairline = on.withValues(alpha: 0.08);

  return base.copyWith(
    colorScheme: const ColorScheme.light(
      surface: kLightSurface,
      surfaceContainerHighest: kLightSurfaceHi,
      primary: kSageLight,
      onPrimary: Colors.white,
      secondary: kPeachLight,
      onSecondary: Colors.white,
      tertiary: kPlumLight,
      onSurface: kOnSurfaceLight,
      error: Color(0xFFB85449),
      outline: Color(0xFFD8D2C6),
    ),
    scaffoldBackgroundColor: kLightScaffold,
    textTheme: _buildTextTheme(base.textTheme, on),
    appBarTheme: AppBarTheme(
      elevation: 0,
      scrolledUnderElevation: 0,
      backgroundColor: kLightScaffold.withValues(alpha: 0.85),
      surfaceTintColor: Colors.transparent,
      foregroundColor: on,
      centerTitle: false,
      titleTextStyle: GoogleFonts.fraunces(
        color: on,
        fontSize: 22,
        fontWeight: FontWeight.w600,
        letterSpacing: -0.4,
      ),
    ),
    cardTheme: CardThemeData(
      color: kLightSurface,
      elevation: 0,
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: hairline),
      ),
      shadowColor: on.withValues(alpha: 0.08),
    ),
    dialogTheme: DialogThemeData(
      backgroundColor: kLightSurface,
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(22),
        side: BorderSide(color: hairline),
      ),
      titleTextStyle: GoogleFonts.fraunces(
        fontSize: 22,
        fontWeight: FontWeight.w600,
        color: on,
        letterSpacing: -0.3,
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: kLightSurfaceHi.withValues(alpha: 0.5),
      hintStyle: TextStyle(color: on.withValues(alpha: 0.4)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: hairline),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: hairline),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: const BorderSide(color: kSageLight, width: 1.4),
      ),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        foregroundColor: Colors.white,
        backgroundColor: kSageLight,
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
        elevation: 0,
        shadowColor: Colors.transparent,
        textStyle: GoogleFonts.manrope(
          fontWeight: FontWeight.w600,
          letterSpacing: 0.1,
        ),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: kSageLight,
        side: BorderSide(color: kSageLight.withValues(alpha: 0.4)),
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
        textStyle: GoogleFonts.manrope(fontWeight: FontWeight.w600),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: kSageLight,
        textStyle: GoogleFonts.manrope(fontWeight: FontWeight.w600),
      ),
    ),
    iconButtonTheme: IconButtonThemeData(
      style: IconButton.styleFrom(
        foregroundColor: on.withValues(alpha: 0.75),
        hoverColor: kSageLight.withValues(alpha: 0.08),
      ),
    ),
    chipTheme: ChipThemeData(
      backgroundColor: kLightSurfaceHi,
      selectedColor: kSageLight.withValues(alpha: 0.15),
      labelStyle: GoogleFonts.manrope(color: on, fontWeight: FontWeight.w500),
      side: BorderSide(color: hairline),
      shape: const StadiumBorder(),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
    ),
    dividerTheme: DividerThemeData(color: hairline, space: 1, thickness: 1),
    snackBarTheme: SnackBarThemeData(
      backgroundColor: const Color(0xFF2A2F2C),
      contentTextStyle: GoogleFonts.manrope(color: Colors.white),
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
    tooltipTheme: TooltipThemeData(
      decoration: BoxDecoration(
        color: const Color(0xFF2A2F2C),
        borderRadius: BorderRadius.circular(8),
      ),
      textStyle: GoogleFonts.manrope(color: Colors.white, fontSize: 12),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    ),
  );
}

ThemeData neonDarkTheme(BuildContext ctx) {
  final base = ThemeData.dark(useMaterial3: true);
  const on = kOnSurfaceDark;
  final hairline = on.withValues(alpha: 0.08);

  return base.copyWith(
    colorScheme: const ColorScheme.dark(
      surface: kPanelDark,
      surfaceContainerHighest: kPanelDarkHi,
      primary: kSageDark,
      onPrimary: Color(0xFF0F1A14),
      secondary: kPeachDark,
      onSecondary: Color(0xFF2A140A),
      tertiary: kPlumDark,
      onSurface: kOnSurfaceDark,
      error: Color(0xFFE89A8B),
      outline: Color(0xFF2A2E29),
    ),
    scaffoldBackgroundColor: kBgDark,
    textTheme: _buildTextTheme(base.textTheme, on),
    appBarTheme: AppBarTheme(
      elevation: 0,
      scrolledUnderElevation: 0,
      backgroundColor: kBgDark.withValues(alpha: 0.85),
      surfaceTintColor: Colors.transparent,
      foregroundColor: on,
      centerTitle: false,
      titleTextStyle: GoogleFonts.fraunces(
        color: on,
        fontSize: 22,
        fontWeight: FontWeight.w600,
        letterSpacing: -0.4,
      ),
    ),
    cardTheme: CardThemeData(
      color: kPanelDark,
      elevation: 0,
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: hairline),
      ),
      shadowColor: Colors.black.withValues(alpha: 0.4),
    ),
    dialogTheme: DialogThemeData(
      backgroundColor: kPanelDark,
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(22),
        side: BorderSide(color: hairline),
      ),
      titleTextStyle: GoogleFonts.fraunces(
        fontSize: 22,
        fontWeight: FontWeight.w600,
        color: on,
        letterSpacing: -0.3,
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: kPanelDarkHi.withValues(alpha: 0.6),
      hintStyle: TextStyle(color: on.withValues(alpha: 0.4)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: hairline),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: hairline),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: const BorderSide(color: kSageDark, width: 1.4),
      ),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        foregroundColor: const Color(0xFF0F1A14),
        backgroundColor: kSageDark,
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
        elevation: 0,
        shadowColor: Colors.transparent,
        textStyle: GoogleFonts.manrope(
          fontWeight: FontWeight.w600,
          letterSpacing: 0.1,
        ),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: kSageDark,
        side: BorderSide(color: kSageDark.withValues(alpha: 0.4)),
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
        textStyle: GoogleFonts.manrope(fontWeight: FontWeight.w600),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: kSageDark,
        textStyle: GoogleFonts.manrope(fontWeight: FontWeight.w600),
      ),
    ),
    iconButtonTheme: IconButtonThemeData(
      style: IconButton.styleFrom(
        foregroundColor: on.withValues(alpha: 0.75),
        hoverColor: kSageDark.withValues(alpha: 0.1),
      ),
    ),
    chipTheme: ChipThemeData(
      backgroundColor: kPanelDarkHi,
      selectedColor: kSageDark.withValues(alpha: 0.18),
      labelStyle: GoogleFonts.manrope(color: on, fontWeight: FontWeight.w500),
      side: BorderSide(color: hairline),
      shape: const StadiumBorder(),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
    ),
    dividerTheme: DividerThemeData(color: hairline, space: 1, thickness: 1),
    snackBarTheme: SnackBarThemeData(
      backgroundColor: kPanelDarkHi,
      contentTextStyle: GoogleFonts.manrope(color: on),
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: BorderSide(color: hairline),
      ),
    ),
    tooltipTheme: TooltipThemeData(
      decoration: BoxDecoration(
        color: kPanelDarkHi,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: hairline),
      ),
      textStyle: GoogleFonts.manrope(color: on, fontSize: 12),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    ),
  );
}
