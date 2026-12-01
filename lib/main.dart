import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'theme/neon_theme.dart';
import 'features/dashboard/dashboard_page.dart';

final themeNotifier = ValueNotifier<ThemeMode>(ThemeMode.dark);

Future<void> main() async {
  await initializeDateFormatting('ru_RU');
  runApp(
    ValueListenableBuilder<ThemeMode>(
      valueListenable: themeNotifier,
      builder:
          (context, mode, __) => MaterialApp(
            debugShowCheckedModeBanner: false,
            locale: const Locale('ru'),
            supportedLocales: const [Locale('ru')],
            localizationsDelegates: GlobalMaterialLocalizations.delegates,
            themeMode: mode,
            theme: neonLightTheme(context),
            darkTheme: neonDarkTheme(context),
            home: DashboardPage(themeNotifier: themeNotifier),
          ),
    ),
  );
}
