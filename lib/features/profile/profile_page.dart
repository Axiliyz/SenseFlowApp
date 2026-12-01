import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../widgets/neon_card.dart';

class ProfilePage extends StatelessWidget {
  final ValueNotifier<ThemeMode> themeNotifier;
  final int totalSessions;
  final DateTime? lastSessionDate;

  const ProfilePage({
    super.key,
    required this.themeNotifier,
    required this.totalSessions,
    required this.lastSessionDate,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    String lastStr =
        lastSessionDate != null
            ? '${lastSessionDate!.day.toString().padLeft(2, '0')}.'
                '${lastSessionDate!.month.toString().padLeft(2, '0')}.'
                '${lastSessionDate!.year} '
                '${lastSessionDate!.hour.toString().padLeft(2, '0')}:'
                '${lastSessionDate!.minute.toString().padLeft(2, '0')}'
            : '—';

    return Scaffold(
      appBar: AppBar(
        title: const Text('Профиль'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back, size: 20),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 720),
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // Stat tiles
                Row(
                  children: [
                    Expanded(
                      child: _StatTile(
                        eyebrow: 'Всего',
                        value: '$totalSessions',
                        label: 'сессий',
                        accent: scheme.primary,
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: _StatTile(
                        eyebrow: 'Последняя',
                        value: lastStr,
                        label: 'запись',
                        accent: scheme.secondary,
                        compact: true,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),

                // Theme card
                NeonCard(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _SectionTitle(
                        title: 'Внешний вид',
                        accent: scheme.primary,
                      ),
                      const SizedBox(height: 14),
                      ValueListenableBuilder<ThemeMode>(
                        valueListenable: themeNotifier,
                        builder: (_, mode, __) {
                          return Row(
                            children: [
                              _ThemeOption(
                                label: 'Светлая',
                                icon: Icons.light_mode_outlined,
                                selected: mode == ThemeMode.light,
                                onTap:
                                    () => themeNotifier.value = ThemeMode.light,
                              ),
                              const SizedBox(width: 12),
                              _ThemeOption(
                                label: 'Тёмная',
                                icon: Icons.dark_mode_outlined,
                                selected: mode == ThemeMode.dark,
                                onTap:
                                    () => themeNotifier.value = ThemeMode.dark,
                              ),
                              const SizedBox(width: 12),
                              _ThemeOption(
                                label: 'Системная',
                                icon: Icons.settings_suggest_outlined,
                                selected: mode == ThemeMode.system,
                                onTap:
                                    () =>
                                        themeNotifier.value = ThemeMode.system,
                              ),
                            ],
                          );
                        },
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SectionTitle extends StatelessWidget {
  final String title;
  final Color accent;
  const _SectionTitle({required this.title, required this.accent});

  @override
  Widget build(BuildContext context) {
    final on = Theme.of(context).colorScheme.onSurface;
    return Row(
      children: [
        Text(
          title,
          style: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.7),
            fontSize: 13,
            fontWeight: FontWeight.w600,
            letterSpacing: 0,
          ),
        ),
      ],
    );
  }
}

class _StatTile extends StatelessWidget {
  final String eyebrow;
  final String value;
  final String label;
  final Color accent;
  final bool compact;
  const _StatTile({
    required this.eyebrow,
    required this.value,
    required this.label,
    required this.accent,
    this.compact = false,
  });

  @override
  Widget build(BuildContext context) {
    final on = Theme.of(context).colorScheme.onSurface;
    return NeonCard(
      accent: accent,
      padding: const EdgeInsets.fromLTRB(24, 22, 22, 22),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            eyebrow,
            style: GoogleFonts.manrope(
              color: accent,
              fontSize: 13,
              fontWeight: FontWeight.w600,
              letterSpacing: 0,
            ),
          ),
          const SizedBox(height: 12),
          Text(
            value,
            style: GoogleFonts.fraunces(
              color: on,
              fontSize: compact ? 20 : 36,
              fontWeight: FontWeight.w600,
              letterSpacing: -0.6,
              height: 1.05,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: GoogleFonts.manrope(
              color: on.withValues(alpha: 0.55),
              fontSize: 13,
            ),
          ),
        ],
      ),
    );
  }
}

class _ThemeOption extends StatefulWidget {
  final String label;
  final IconData icon;
  final bool selected;
  final VoidCallback onTap;
  const _ThemeOption({
    required this.label,
    required this.icon,
    required this.selected,
    required this.onTap,
  });

  @override
  State<_ThemeOption> createState() => _ThemeOptionState();
}

class _ThemeOptionState extends State<_ThemeOption> {
  bool _hover = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    return Expanded(
      child: MouseRegion(
        onEnter: (_) => setState(() => _hover = true),
        onExit: (_) => setState(() => _hover = false),
        cursor: SystemMouseCursors.click,
        child: GestureDetector(
          onTap: widget.onTap,
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 180),
            padding: const EdgeInsets.symmetric(vertical: 18),
            decoration: BoxDecoration(
              color:
                  widget.selected
                      ? scheme.primary.withValues(alpha: 0.12)
                      : (_hover
                          ? on.withValues(alpha: 0.04)
                          : Colors.transparent),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(
                color:
                    widget.selected
                        ? scheme.primary.withValues(alpha: 0.4)
                        : on.withValues(alpha: 0.08),
                width: widget.selected ? 1.4 : 1,
              ),
            ),
            child: Column(
              children: [
                Icon(
                  widget.icon,
                  size: 22,
                  color:
                      widget.selected
                          ? scheme.primary
                          : on.withValues(alpha: 0.7),
                ),
                const SizedBox(height: 8),
                Text(
                  widget.label,
                  style: GoogleFonts.manrope(
                    color: widget.selected ? scheme.primary : on,
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
