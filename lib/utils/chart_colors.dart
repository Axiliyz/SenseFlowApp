import 'package:flutter/material.dart';
import '../theme/neon_colors.dart';

class ChartColors {
  Color pulse1(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark ? kSageDark : kSageLight;

  Color pulse2(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark
          ? kPeachDark
          : kPeachLight;

  Color resistance(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark ? kGoldDark : kGoldLight;

  Color dPulse1(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark ? kPlumDark : kPlumLight;

  Color dPulse2(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark
          ? kDustyBlueDark
          : kDustyBlueLight;
}

Color axisTextColor(BuildContext context) =>
    Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.5);

Color gridLineColor(BuildContext context) =>
    Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.06);

Color chartBgColor(BuildContext context) =>
    Theme.of(context).brightness == Brightness.dark
        ? kPanelDarkHi.withValues(alpha: 0.55)
        : kLightSurfaceHi.withValues(alpha: 0.45);
