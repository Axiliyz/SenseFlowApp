import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../../models/session.dart';
import '../../../../widgets/neon_card.dart';

class RecentSessions extends StatelessWidget {
  final List<Session> sessions;
  final String? currentSessionName;
  final void Function(Session s) onTap;
  const RecentSessions({
    super.key,
    required this.sessions,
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
                  'Недавние сессии',
                  style: GoogleFonts.manrope(
                    color: on.withValues(alpha: 0.7),
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0,
                  ),
                ),
                const Spacer(),
                Text(
                  '${sessions.length}',
                  style: GoogleFonts.manrope(
                    color: on.withValues(alpha: 0.5),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          if (sessions.isEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
              child: Text(
                'Нет загруженных сессий',
                style: GoogleFonts.manrope(
                  color: on.withValues(alpha: 0.5),
                  fontSize: 13,
                  fontStyle: FontStyle.italic,
                ),
              ),
            ),
          Flexible(
            child: ListView.builder(
              shrinkWrap: true,
              padding: const EdgeInsets.fromLTRB(8, 0, 8, 14),
              itemCount: sessions.length > 8 ? 8 : sessions.length,
              itemBuilder:
                  (_, i) => _SessionRow(
                    session: sessions[i],
                    isActive: currentSessionName == sessions[i].name,
                    onTap: () => onTap(sessions[i]),
                    showDate: true,
                  ),
            ),
          ),
        ],
      ),
    );
  }
}

class _SessionRow extends StatefulWidget {
  final Session session;
  final bool isActive;
  final bool showDate;
  final VoidCallback onTap;
  const _SessionRow({
    required this.session,
    required this.isActive,
    required this.onTap,
    required this.showDate,
  });

  @override
  State<_SessionRow> createState() => _SessionRowState();
}

class _SessionRowState extends State<_SessionRow> {
  bool _hover = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    final d = widget.session.date;
    final dd = d.day.toString().padLeft(2, '0');
    final mm = d.month.toString().padLeft(2, '0');
    final hh = d.hour.toString().padLeft(2, '0');
    final mi = d.minute.toString().padLeft(2, '0');

    final activeBg = scheme.primary.withValues(alpha: 0.12);
    final hoverBg = on.withValues(alpha: 0.04);

    return MouseRegion(
      onEnter: (_) => setState(() => _hover = true),
      onExit: (_) => setState(() => _hover = false),
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: widget.onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 140),
          margin: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
          decoration: BoxDecoration(
            color:
                widget.isActive
                    ? activeBg
                    : (_hover ? hoverBg : Colors.transparent),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Row(
            children: [
              Container(
                width: 6,
                height: 36,
                decoration: BoxDecoration(
                  color:
                      widget.isActive
                          ? scheme.primary
                          : on.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(3),
                ),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      widget.showDate ? '$dd.$mm.${d.year}' : '$hh:$mi',
                      style: GoogleFonts.manrope(
                        color: widget.isActive ? scheme.primary : on,
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    if (widget.showDate) ...[
                      const SizedBox(height: 2),
                      Text(
                        '$hh:$mi',
                        style: GoogleFonts.manrope(
                          color: on.withValues(alpha: 0.55),
                          fontSize: 12,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
              if (widget.isActive)
                Icon(
                  Icons.arrow_forward_rounded,
                  size: 16,
                  color: scheme.primary,
                )
              else
                Icon(
                  Icons.chevron_right_rounded,
                  size: 18,
                  color: on.withValues(alpha: 0.3),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
