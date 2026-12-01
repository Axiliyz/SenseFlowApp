import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../services/data_loader.dart';
import '../../models/session.dart';
import '../../utils/chart_colors.dart';
import 'widgets/graphs.dart';
import 'widgets/calendar_panel.dart';
import 'widgets/recent_sessions.dart';
import 'widgets/day_sessions.dart';
import 'widgets/notes_block.dart';
import '../profile/profile_page.dart';
import '../compare/compare_page.dart';
import '../settings/settings_page.dart';
import 'widgets/ai_summary.dart';

class DashboardPage extends StatefulWidget {
  final ValueNotifier<ThemeMode> themeNotifier;
  const DashboardPage({super.key, required this.themeNotifier});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  final repo = SessionRepository();
  List<Session> sessions = [];
  Session? current;
  DateTime focusedDay = DateTime.now();
  DateTime selectedDay = DateTime.now();
  List<Session> sessionsForSelectedDay = [];
  final chartColors = ChartColors();

  @override
  void initState() {
    super.initState();
    _loadSessions();
  }

  Future<void> _loadSessions() async {
    final loaded = await repo.pickAndLoadSessions();
    if (loaded.isEmpty) return;

    setState(() {
      sessions = loaded;
      current = sessions.first;
      _filterSessionsByDay(selectedDay);
    });
  }

  void _filterSessionsByDay(DateTime day) {
    setState(() {
      selectedDay = day;
      focusedDay = day;
      sessionsForSelectedDay =
          sessions
              .where(
                (s) =>
                    s.date.year == day.year &&
                    s.date.month == day.month &&
                    s.date.day == day.day,
              )
              .toList();
    });
  }

  @override
  Widget build(BuildContext context) {
    final isWide = MediaQuery.of(context).size.width > 900;
    return Scaffold(
      body: Stack(
        children: [
          SafeArea(
            child: Column(
              children: [
                _buildAppBar(context),
                Expanded(
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Expanded(
                        flex: 2,
                        child: SingleChildScrollView(
                          padding: EdgeInsets.fromLTRB(
                            28,
                            8,
                            isWide ? 16 : 28,
                            28,
                          ),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              _PageHeading(
                                eyebrow: 'Сводка',
                                title:
                                    current != null
                                        ? _formatSessionTitle(current!)
                                        : 'Сессии не загружены',
                                subtitle:
                                    current != null
                                        ? 'Подробный анализ выбранной сессии'
                                        : 'Загрузите данные, чтобы увидеть аналитику',
                              ),
                              const SizedBox(height: 16),
                              if (current != null) ...[
                                AiSummaryCard(session: current),
                                const SizedBox(height: 16),
                                SessionGraphs(
                                  session: current!,
                                  colors: chartColors,
                                ),
                                const SizedBox(height: 16),
                                NotesBlock(
                                  session: current,
                                  onChanged: (notes) {
                                    setState(() {
                                      current = Session(
                                        name: current!.name,
                                        date: current!.date,
                                        pulse1: current!.pulse1,
                                        pulse2: current!.pulse2,
                                        resistance: current!.resistance,
                                        dPulse1: current!.dPulse1,
                                        dPulse2: current!.dPulse2,
                                        durationInSeconds:
                                            current!.durationInSeconds,
                                        notes: notes,
                                      );
                                      final idx = sessions.indexWhere(
                                        (s) => s.name == current!.name,
                                      );
                                      if (idx != -1) {
                                        sessions[idx] = current!;
                                        if (sessionsForSelectedDay.isNotEmpty) {
                                          final dayIdx = sessionsForSelectedDay
                                              .indexWhere(
                                                (s) => s.name == current!.name,
                                              );
                                          if (dayIdx != -1) {
                                            sessionsForSelectedDay[dayIdx] =
                                                current!;
                                          }
                                        }
                                      }
                                    });
                                  },
                                ),
                              ] else
                                _EmptyState(onLoad: _loadSessions),
                            ],
                          ),
                        ),
                      ),
                      if (isWide)
                        Container(
                          width: 320,
                          padding: const EdgeInsets.fromLTRB(8, 8, 28, 28),
                          child: Column(
                            children: [
                              CalendarPanel(
                                focusedDay: focusedDay,
                                selectedDay: selectedDay,
                                onDaySelected: (sel, foc) {
                                  setState(() {
                                    selectedDay = sel;
                                    focusedDay = foc;
                                    _filterSessionsByDay(sel);
                                  });
                                },
                              ),
                              const SizedBox(height: 12),
                              Expanded(
                                child:
                                    sessionsForSelectedDay.isEmpty
                                        ? RecentSessions(
                                          sessions: sessions,
                                          currentSessionName: current?.name,
                                          onTap:
                                              (s) =>
                                                  setState(() => current = s),
                                        )
                                        : DaySessions(
                                          sessionsForDay:
                                              sessionsForSelectedDay,
                                          currentSessionName: current?.name,
                                          onTap:
                                              (s) =>
                                                  setState(() => current = s),
                                        ),
                              ),
                            ],
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  String _formatSessionTitle(Session s) {
    final d = s.date;
    final dd = d.day.toString().padLeft(2, '0');
    final mm = d.month.toString().padLeft(2, '0');
    final hh = d.hour.toString().padLeft(2, '0');
    final mi = d.minute.toString().padLeft(2, '0');
    return 'Сессия $dd.$mm.${d.year} · $hh:$mi';
  }

  Widget _buildAppBar(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;

    return Padding(
      padding: const EdgeInsets.fromLTRB(28, 20, 16, 16),
      child: Row(
        children: [
          // Wordmark with monogram
          Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(10),
              color: scheme.primary,
            ),
            alignment: Alignment.center,
            child: Text(
              'S',
              style: GoogleFonts.fraunces(
                color: scheme.onPrimary,
                fontSize: 22,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          const SizedBox(width: 14),
          Text(
            'SenseFlow',
            style: GoogleFonts.fraunces(
              color: on,
              fontSize: 22,
              fontWeight: FontWeight.w600,
              letterSpacing: -0.4,
            ),
          ),
          const Spacer(),
          _AppBarAction(
            icon: Icons.file_upload_outlined,
            tooltip: 'Загрузить файлы',
            onPressed: _loadSessions,
            primary: true,
          ),
          const SizedBox(width: 8),
          _AppBarAction(
            icon: Icons.help_outline,
            tooltip: 'Руководство',
            onPressed: _showGuide,
          ),
          _AppBarAction(
            icon: Icons.compare_arrows,
            tooltip: 'Сравнить',
            onPressed: () {
              if (sessions.isEmpty) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Сначала загрузите сессии')),
                );
                return;
              }
              Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (_) => ComparePage(sessions: sessions),
                ),
              );
            },
          ),
          _AppBarAction(
            icon: Icons.settings_outlined,
            tooltip: 'Настройки',
            onPressed: () {
              Navigator.of(context).push(
                MaterialPageRoute(
                  builder:
                      (_) => SettingsPage(themeNotifier: widget.themeNotifier),
                ),
              );
            },
          ),
          const SizedBox(width: 8),
          GestureDetector(
            onTap: () {
              Navigator.of(context).push(
                MaterialPageRoute(
                  builder:
                      (_) => ProfilePage(
                        themeNotifier: widget.themeNotifier,
                        totalSessions: sessions.length,
                        lastSessionDate:
                            sessions.isNotEmpty ? sessions.first.date : null,
                      ),
                ),
              );
            },
            child: MouseRegion(
              cursor: SystemMouseCursors.click,
              child: Container(
                width: 38,
                height: 38,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: scheme.primary.withValues(alpha: 0.15),
                  border: Border.all(
                    color: scheme.primary.withValues(alpha: 0.3),
                  ),
                ),
                alignment: Alignment.center,
                child: Text(
                  'SF',
                  style: GoogleFonts.manrope(
                    color: scheme.primary,
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _showGuide() {
    showDialog(
      context: context,
      builder: (context) {
        final on = Theme.of(context).colorScheme.onSurface;
        const items = [
          ('Загрузка', 'Нажмите «Загрузить файлы», чтобы выбрать сессии'),
          ('Просмотр', 'Кликните на сессию справа, чтобы увидеть графики'),
          ('Календарь', 'Используйте календарь для фильтрации по дате'),
          ('Заметки', 'Добавляйте заметки и проходите тест самочувствия'),
          ('Анализ', 'Применяйте фильтры и сравнивайте сессии'),
          ('Экспорт', 'Сохраняйте отчёты в CSV, XLSX или PDF'),
        ];
        return AlertDialog(
          title: const Text('Как пользоваться'),
          content: SizedBox(
            width: 460,
            child: SingleChildScrollView(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  for (var i = 0; i < items.length; i++)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 14),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Container(
                            width: 26,
                            height: 26,
                            margin: const EdgeInsets.only(top: 2, right: 14),
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              color: Theme.of(
                                context,
                              ).colorScheme.primary.withValues(alpha: 0.12),
                            ),
                            alignment: Alignment.center,
                            child: Text(
                              '${i + 1}',
                              style: GoogleFonts.manrope(
                                color: Theme.of(context).colorScheme.primary,
                                fontSize: 12,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  items[i].$1,
                                  style: TextStyle(
                                    fontWeight: FontWeight.w700,
                                    color: on,
                                  ),
                                ),
                                const SizedBox(height: 2),
                                Text(
                                  items[i].$2,
                                  style: TextStyle(
                                    color: on.withValues(alpha: 0.7),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                ],
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text('Закрыть'),
            ),
          ],
        );
      },
    );
  }
}

class _AppBarAction extends StatefulWidget {
  final IconData icon;
  final String tooltip;
  final VoidCallback onPressed;
  final bool primary;
  const _AppBarAction({
    required this.icon,
    required this.tooltip,
    required this.onPressed,
    this.primary = false,
  });

  @override
  State<_AppBarAction> createState() => _AppBarActionState();
}

class _AppBarActionState extends State<_AppBarAction> {
  bool _hover = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    final isPrimary = widget.primary;

    return Tooltip(
      message: widget.tooltip,
      child: MouseRegion(
        onEnter: (_) => setState(() => _hover = true),
        onExit: (_) => setState(() => _hover = false),
        cursor: SystemMouseCursors.click,
        child: GestureDetector(
          onTap: widget.onPressed,
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 160),
            margin: const EdgeInsets.symmetric(horizontal: 2),
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            decoration: BoxDecoration(
              color:
                  isPrimary
                      ? (_hover
                          ? scheme.primary
                          : scheme.primary.withValues(alpha: 0.92))
                      : (_hover
                          ? on.withValues(alpha: 0.06)
                          : Colors.transparent),
              borderRadius: BorderRadius.circular(999),
              border:
                  isPrimary
                      ? null
                      : Border.all(
                        color: on.withValues(alpha: _hover ? 0.12 : 0.08),
                      ),
            ),
            child: Icon(
              widget.icon,
              size: 18,
              color: isPrimary ? Colors.white : on.withValues(alpha: 0.85),
            ),
          ),
        ),
      ),
    );
  }
}

class _PageHeading extends StatelessWidget {
  final String eyebrow;
  final String title;
  final String subtitle;
  const _PageHeading({
    required this.eyebrow,
    required this.title,
    required this.subtitle,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Text(
              eyebrow,
              style: GoogleFonts.manrope(
                color: scheme.primary,
                fontSize: 13,
                fontWeight: FontWeight.w600,
                letterSpacing: 0,
              ),
            ),
          ],
        ),
        const SizedBox(height: 10),
        Text(title, style: Theme.of(context).textTheme.displaySmall),
        const SizedBox(height: 4),
        Text(
          subtitle,
          style: GoogleFonts.manrope(
            color: on.withValues(alpha: 0.6),
            fontSize: 14,
            height: 1.5,
          ),
        ),
      ],
    );
  }
}

class _EmptyState extends StatelessWidget {
  final VoidCallback onLoad;
  const _EmptyState({required this.onLoad});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;

    return Container(
      margin: const EdgeInsets.only(top: 24),
      padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 56),
      decoration: BoxDecoration(
        color: scheme.surface,
        borderRadius: BorderRadius.circular(28),
        border: Border.all(color: on.withValues(alpha: 0.07)),
      ),
      child: Column(
        children: [
          Container(
            width: 72,
            height: 72,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: LinearGradient(
                colors: [
                  scheme.primary.withValues(alpha: 0.18),
                  scheme.tertiary.withValues(alpha: 0.18),
                ],
              ),
            ),
            child: Icon(Icons.spa_outlined, color: scheme.primary, size: 32),
          ),
          const SizedBox(height: 20),
          Text(
            'Готово к работе',
            style: Theme.of(context).textTheme.headlineMedium,
          ),
          const SizedBox(height: 8),
          Text(
            'Загрузите файлы сессий, чтобы увидеть\nграфики, статистику и подсказки.',
            textAlign: TextAlign.center,
            style: GoogleFonts.manrope(
              color: on.withValues(alpha: 0.6),
              fontSize: 14,
              height: 1.55,
            ),
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: onLoad,
            icon: const Icon(Icons.file_upload_outlined, size: 18),
            label: const Text('Загрузить файлы'),
          ),
        ],
      ),
    );
  }
}

class SessionGraphs extends StatelessWidget {
  final Session session;
  final ChartColors colors;

  const SessionGraphs({super.key, required this.session, required this.colors});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (session.pulse1.isNotEmpty)
          SingleGraphCard(
            title: 'Пульс 1',
            data: session.pulse1,
            color: colors.pulse1(context),
            isResistance: false,
            currentSession: session,
          ),
        if (session.pulse2.isNotEmpty)
          SingleGraphCard(
            title: 'Пульс 2',
            data: session.pulse2,
            color: colors.pulse2(context),
            isResistance: false,
            currentSession: session,
          ),
        if (session.resistance.isNotEmpty)
          SingleGraphCard(
            title: 'Сопротивление',
            data: session.resistance,
            color: colors.resistance(context),
            isResistance: true,
            currentSession: session,
          ),
        if (session.dPulse1.isNotEmpty && session.dPulse2.isNotEmpty)
          DoubleGraphCard(
            title: 'Дополнительные показания',
            data1: session.dPulse1,
            data2: session.dPulse2,
            color1: colors.dPulse1(context),
            color2: colors.dPulse2(context),
            currentSession: session,
          ),
      ],
    );
  }
}
