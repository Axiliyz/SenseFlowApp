import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../../models/session.dart';
import '../../../../widgets/neon_card.dart';

class DaySessions extends StatelessWidget {
  final List<Session> sessionsForDay;
  final String? currentSessionName;
  final void Function(Session s) onTap;
  const DaySessions({
    super.key,
    required this.sessionsForDay,
    required this.currentSessionName,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;

    return NeonCard(
      padding: EdgeInsets.zero,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 18, 20, 12),
            child: Row(
              children: [
                Text(
                  'Выбранный день',
                  style: GoogleFonts.manrope(
                    color: on.withValues(alpha: 0.7),
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0,
                  ),
                ),
                const Spacer(),
                Text(
                  '${sessionsForDay.length}',
                  style: GoogleFonts.manrope(
                    color: on.withValues(alpha: 0.5),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          if (sessionsForDay.isEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
              child: Text(
                'Нет измерений в этот день',
                style: GoogleFonts.manrope(
                  color: on.withValues(alpha: 0.5),
                  fontSize: 13,
                  fontStyle: FontStyle.italic,
                ),
              ),
            )
          else
            Flexible(
              child: ListView.builder(
                shrinkWrap: true,
                padding: const EdgeInsets.fromLTRB(8, 0, 8, 14),
                itemCount: sessionsForDay.length,
                itemBuilder: (_, i) {
                  final s = sessionsForDay[i];
                  final isActive = currentSessionName == s.name;
                  return _DayRow(
                    session: s,
                    isActive: isActive,
                    onTap: () => onTap(s),
                  );
                },
              ),
            ),
        ],
      ),
    );
  }
}

class _DayRow extends StatefulWidget {
  final Session session;
  final bool isActive;
  final VoidCallback onTap;
  const _DayRow({
    required this.session,
    required this.isActive,
    required this.onTap,
  });

  @override
  State<_DayRow> createState() => _DayRowState();
}

class _DayRowState extends State<_DayRow> {
  bool _hover = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    final d = widget.session.date;
    final hh = d.hour.toString().padLeft(2, '0');
    final mi = d.minute.toString().padLeft(2, '0');
    final ss = d.second.toString().padLeft(2, '0');

    return MouseRegion(
      onEnter: (_) => setState(() => _hover = true),
      onExit: (_) => setState(() => _hover = false),
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: widget.onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 140),
          margin: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          decoration: BoxDecoration(
            color:
                widget.isActive
                    ? scheme.primary.withValues(alpha: 0.12)
                    : (_hover
                        ? on.withValues(alpha: 0.04)
                        : Colors.transparent),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Row(
            children: [
              Container(
                width: 8,
                height: 8,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color:
                      widget.isActive
                          ? scheme.primary
                          : on.withValues(alpha: 0.2),
                ),
              ),
              const SizedBox(width: 14),
              Text(
                '$hh:$mi',
                style: GoogleFonts.manrope(
                  color: widget.isActive ? scheme.primary : on,
                  fontSize: 15,
                  fontWeight: FontWeight.w700,
                  fontFeatures: const [FontFeature.tabularFigures()],
                ),
              ),
              const SizedBox(width: 6),
              Text(
                ':$ss',
                style: GoogleFonts.manrope(
                  color: on.withValues(alpha: 0.45),
                  fontSize: 13,
                  fontWeight: FontWeight.w500,
                  fontFeatures: const [FontFeature.tabularFigures()],
                ),
              ),
              const Spacer(),
              Icon(
                widget.isActive
                    ? Icons.arrow_forward_rounded
                    : Icons.chevron_right_rounded,
                size: widget.isActive ? 16 : 18,
                color:
                    widget.isActive
                        ? scheme.primary
                        : on.withValues(alpha: 0.3),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
