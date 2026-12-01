import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:table_calendar/table_calendar.dart';
import '../../../../widgets/neon_card.dart';

class CalendarPanel extends StatelessWidget {
  final DateTime focusedDay;
  final DateTime selectedDay;
  final void Function(DateTime sel, DateTime foc) onDaySelected;

  const CalendarPanel({
    super.key,
    required this.focusedDay,
    required this.selectedDay,
    required this.onDaySelected,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return NeonCard(
      padding: const EdgeInsets.fromLTRB(8, 4, 8, 8),
      child: TableCalendar(
        firstDay: DateTime.utc(2020, 1, 1),
        lastDay: DateTime.utc(2030, 12, 31),
        focusedDay: focusedDay,
        selectedDayPredicate: (d) => isSameDay(selectedDay, d),
        onDaySelected: onDaySelected,
        locale: 'ru_RU',
        startingDayOfWeek: StartingDayOfWeek.monday,
        rowHeight: 36,
        daysOfWeekHeight: 26,
        calendarStyle: CalendarStyle(
          selectedDecoration: BoxDecoration(
            color: scheme.primary,
            shape: BoxShape.circle,
          ),
          todayDecoration: BoxDecoration(
            color: scheme.primary.withValues(alpha: 0.18),
            shape: BoxShape.circle,
            border: Border.all(color: scheme.primary.withValues(alpha: 0.5)),
          ),
          defaultTextStyle: GoogleFonts.manrope(
            color: on,
            fontWeight: FontWeight.w500,
            fontFeatures: const [FontFeature.tabularFigures()],
          ),
          weekendTextStyle: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.55),
            fontWeight: FontWeight.w500,
          ),
          outsideTextStyle: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.25),
            fontWeight: FontWeight.w500,
          ),
          selectedTextStyle: GoogleFonts.manrope(
            color: isDark ? const Color(0xFF0F1A14) : Colors.white,
            fontWeight: FontWeight.w700,
          ),
          todayTextStyle: GoogleFonts.manrope(
            color: scheme.primary,
            fontWeight: FontWeight.w700,
          ),
          cellMargin: const EdgeInsets.all(3),
          markerDecoration: BoxDecoration(
            color: scheme.secondary,
            shape: BoxShape.circle,
          ),
        ),
        daysOfWeekStyle: DaysOfWeekStyle(
          weekdayStyle: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.5),
            fontSize: 11,
            fontWeight: FontWeight.w700,
            letterSpacing: 0.6,
          ),
          weekendStyle: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.4),
            fontSize: 11,
            fontWeight: FontWeight.w700,
            letterSpacing: 0.6,
          ),
        ),
        headerStyle: HeaderStyle(
          titleTextFormatter:
              (date, locale) => toBeginningOfSentenceCase(
                DateFormat('LLLL yyyy', locale).format(date),
              ),
          titleTextStyle: GoogleFonts.fraunces(
            color: on,
            fontSize: 16,
            fontWeight: FontWeight.w600,
            letterSpacing: -0.2,
          ),
          formatButtonVisible: false,
          titleCentered: true,
          headerPadding: const EdgeInsets.symmetric(
            vertical: 10,
            horizontal: 4,
          ),
          leftChevronIcon: Icon(
            Icons.chevron_left,
            color: on.withValues(alpha: 0.7),
            size: 20,
          ),
          rightChevronIcon: Icon(
            Icons.chevron_right,
            color: on.withValues(alpha: 0.7),
            size: 20,
          ),
          leftChevronMargin: EdgeInsets.zero,
          rightChevronMargin: EdgeInsets.zero,
        ),
      ),
    );
  }
}
