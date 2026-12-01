import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../models/session.dart';
import '../../../utils/ai_rules.dart';

class AiSummaryCard extends StatelessWidget {
  final Session? session;
  const AiSummaryCard({super.key, required this.session});

  @override
  Widget build(BuildContext context) {
    if (session == null) return const SizedBox.shrink();
    final a = analyzeSession(session!);
    final c = aiColor(context, a.level);
    final on = Theme.of(context).colorScheme.onSurface;

    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        color: Theme.of(context).colorScheme.surface,
        border: Border.all(color: on.withValues(alpha: 0.08)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: c.withValues(alpha: 0.18),
                    border: Border.all(color: c.withValues(alpha: 0.35)),
                  ),
                  alignment: Alignment.center,
                  child: Icon(aiIcon(a.level), color: c, size: 22),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Аналитика сессии',
                        style: GoogleFonts.manrope(
                          color: c,
                          fontSize: 13,
                          fontWeight: FontWeight.w600,
                          letterSpacing: 0,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        a.title,
                        style: GoogleFonts.fraunces(
                          fontSize: 24,
                          fontWeight: FontWeight.w600,
                          color: on,
                          letterSpacing: -0.4,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        a.subtitle,
                        style: GoogleFonts.manrope(
                          color: on.withValues(alpha: 0.7),
                          fontSize: 14,
                          height: 1.5,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            if (a.reasons.isNotEmpty) ...[
              const SizedBox(height: 20),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: a.reasons.map((r) => _pill(context, r, c)).toList(),
              ),
            ],
            const SizedBox(height: 22),
            Container(height: 1, color: on.withValues(alpha: 0.08)),
            const SizedBox(height: 18),
            Row(
              children: [
                Text(
                  'Рекомендации',
                  style: GoogleFonts.manrope(
                    color: on.withValues(alpha: 0.7),
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children:
                  a.suggestions
                      .map(
                        (t) => Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Container(
                                margin: const EdgeInsets.only(
                                  top: 7,
                                  right: 12,
                                ),
                                width: 5,
                                height: 5,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: c,
                                ),
                              ),
                              Expanded(
                                child: Text(
                                  t,
                                  style: GoogleFonts.manrope(
                                    color: on.withValues(alpha: 0.85),
                                    fontSize: 14,
                                    height: 1.55,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      )
                      .toList(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _pill(BuildContext context, String text, Color accent) {
    final on = Theme.of(context).colorScheme.onSurface;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface.withValues(alpha: 0.65),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: on.withValues(alpha: 0.08)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 6,
            height: 6,
            margin: const EdgeInsets.only(right: 8),
            decoration: BoxDecoration(shape: BoxShape.circle, color: accent),
          ),
          Text(
            text,
            style: GoogleFonts.manrope(
              color: on.withValues(alpha: 0.85),
              fontSize: 12,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
