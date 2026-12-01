import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../../models/session.dart';
import '../../../../widgets/neon_card.dart';
import '../../../../services/pdf_export.dart';
import '../../../../services/txt_table_export.dart';
import '../../../../services/raw_files_store.dart';
import '../../../../services/export_service.dart';
import '../../../../widgets/neon_hover_button.dart';
import '../../test/wellness_test.dart';

class NotesBlock extends StatefulWidget {
  final Session? session;
  final void Function(List<String> notes) onChanged;
  const NotesBlock({super.key, required this.session, required this.onChanged});

  @override
  State<NotesBlock> createState() => _NotesBlockState();
}

class _NotesBlockState extends State<NotesBlock> {
  final _export = const ExportService();

  List<List<dynamic>> _buildRowsForExport(Session s) {
    // синхронизируем по индексу, время в секундах по длительности сессии
    final p1 = s.pulse1;
    final p2 = s.pulse2;
    final n = [p1.length, p2.length].reduce((a, b) => a > b ? a : b);
    if (n == 0) return [];
    final dur = s.durationInSeconds <= 0 ? n - 1 : s.durationInSeconds;
    double secAt(int i, int len) {
      if (len <= 1) return 0;
      return dur * i / (len - 1);
    }

    final rows = <List<dynamic>>[];
    for (var i = 0; i < n; i++) {
      final t = secAt(i, n).round();
      final v1 = i < p1.length ? p1[i].y : null;
      final v2 = i < p2.length ? p2[i].y : null;
      rows.add([t, v1, v2]);
    }
    return rows;
  }

  final _controller = TextEditingController();

  @override
  Widget build(BuildContext context) {
    if (widget.session == null) return const SizedBox.shrink();

    final scheme = Theme.of(context).colorScheme;
    final on = scheme.onSurface;
    return NeonCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Row(
                children: [
                  Text(
                    'Заметки и экспорт',
                    style: GoogleFonts.manrope(
                      color: on.withValues(alpha: 0.7),
                      fontSize: 13,
                      fontWeight: FontWeight.w600,
                      letterSpacing: 0,
                    ),
                  ),
                ],
              ),
              Row(
                children: [
                  IconButton(
                    icon: const Icon(Icons.picture_as_pdf_outlined, size: 18),
                    onPressed: () => exportToPdf(context, widget.session!),
                    tooltip: 'Экспорт в PDF',
                  ),
                  SizedBox(width: 4),
                  IconButton(
                    icon: const Icon(Icons.table_view),
                    tooltip: 'Экспорт в CSV',
                    onPressed:
                        widget.session == null
                            ? null
                            : () async {
                              final name = widget.session!.name;
                              final bytes =
                                  RawFilesStore.get(name) ??
                                  RawFilesStore.get('$name.txt');
                              if (bytes != null) {
                                await const TxtTableExport().exportBytesToCsv(
                                  bytes: bytes,
                                  fileBase: 'session_${name}_from_txt',
                                );
                              } else {
                                // fallback: build from Session rows
                                final headers = [
                                  'Time (s)',
                                  'Pulse1',
                                  'Pulse2',
                                ];
                                final rows = _buildRowsForExport(
                                  widget.session!,
                                );
                                await _export.exportCsv(
                                  fileNameWithoutExt: 'session_$name',
                                  headers: headers,
                                  rows: rows,
                                );
                              }
                              if (!context.mounted) return;
                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(content: Text('CSV сохранён')),
                              );
                            },
                  ),
                  IconButton(
                    icon: const Icon(Icons.grid_on),
                    tooltip: 'Экспорт в XLSX',
                    onPressed:
                        widget.session == null
                            ? null
                            : () async {
                              final name = widget.session!.name;
                              final bytes =
                                  RawFilesStore.get(name) ??
                                  RawFilesStore.get('$name.txt');
                              if (bytes != null) {
                                await const TxtTableExport().exportBytesToXlsx(
                                  bytes: bytes,
                                  fileBase: 'session_${name}_from_txt',
                                );
                              } else {
                                final headers = [
                                  'Time (s)',
                                  'Pulse1',
                                  'Pulse2',
                                ];
                                final rows = _buildRowsForExport(
                                  widget.session!,
                                );
                                await _export.exportXlsx(
                                  fileNameWithoutExt: 'session_$name',
                                  headers: headers,
                                  rows: rows,
                                  sheetName: 'Session',
                                );
                              }
                              if (!context.mounted) return;
                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(content: Text('XLSX сохранён')),
                              );
                            },
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 16),
          if (widget.session!.notes.isNotEmpty) ...[
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children:
                  widget.session!.notes
                      .map(
                        (note) => Container(
                          padding: const EdgeInsets.fromLTRB(14, 8, 8, 8),
                          decoration: BoxDecoration(
                            color: scheme.primary.withValues(alpha: 0.1),
                            borderRadius: BorderRadius.circular(999),
                            border: Border.all(
                              color: scheme.primary.withValues(alpha: 0.25),
                            ),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Text(
                                note,
                                style: GoogleFonts.manrope(
                                  color: on,
                                  fontSize: 13,
                                  fontWeight: FontWeight.w500,
                                ),
                              ),
                              const SizedBox(width: 6),
                              InkWell(
                                borderRadius: BorderRadius.circular(999),
                                onTap: () {
                                  final notes = List<String>.from(
                                    widget.session!.notes,
                                  );
                                  notes.remove(note);
                                  widget.onChanged(notes);
                                },
                                child: Padding(
                                  padding: const EdgeInsets.all(2),
                                  child: Icon(
                                    Icons.close,
                                    size: 14,
                                    color: on.withValues(alpha: 0.6),
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      )
                      .toList(),
            ),
            const SizedBox(height: 18),
          ],
          // Quick note buttons
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              NeonHoverButton(
                onPressed: () => _addNote('Хорошее самочувствие'),
                child: const Text('Хорошо'),
              ),
              NeonHoverButton(
                onPressed: () => _addNote('Среднее самочувствие'),
                child: const Text('Средне'),
              ),
              NeonHoverButton(
                onPressed: () => _addNote('Плохое самочувствие'),
                child: const Text('Плохо'),
              ),
              NeonHoverButton(
                onPressed: () => _addNote('Был стресс'),
                child: const Text('Стресс'),
              ),
              NeonHoverButton(
                onPressed: () => _addNote('После тренировки'),
                child: const Text('Тренировка'),
              ),
              NeonHoverButton(
                onPressed: () => _addNote('После еды'),
                child: const Text('После еды'),
              ),
            ],
          ),
          const SizedBox(height: 12),
          // Wellness test CTA
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: scheme.tertiary.withValues(alpha: 0.08),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: scheme.tertiary.withValues(alpha: 0.2)),
            ),
            child: Row(
              children: [
                Container(
                  width: 36,
                  height: 36,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: scheme.tertiary.withValues(alpha: 0.18),
                  ),
                  alignment: Alignment.center,
                  child: Icon(
                    Icons.psychology_outlined,
                    size: 18,
                    color: scheme.tertiary,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Тест самочувствия',
                        style: GoogleFonts.manrope(
                          color: on,
                          fontSize: 14,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      Text(
                        'Несколько вопросов для уточнения анализа',
                        style: GoogleFonts.manrope(
                          color: on.withValues(alpha: 0.6),
                          fontSize: 12,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                NeonHoverButton(
                  onPressed: () {
                    showWellnessTestDialog(
                      context: context,
                      session: widget.session!,
                      onSaved: widget.onChanged,
                    );
                  },
                  child: const Text('Пройти'),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _controller,
                  decoration: const InputDecoration(
                    hintText: 'Добавить заметку...',
                    isDense: true,
                  ),
                  onSubmitted: (text) {
                    if (text.isNotEmpty) {
                      _addNote(text);
                      _controller.clear();
                    }
                  },
                ),
              ),
              IconButton(
                icon: const Icon(Icons.add),
                onPressed: () {
                  if (_controller.text.isNotEmpty) {
                    _addNote(_controller.text);
                    _controller.clear();
                  }
                },
              ),
            ],
          ),
        ],
      ),
    );
  }

  void _addNote(String note) {
    if (widget.session != null) {
      final notes = List<String>.from(widget.session!.notes);
      if (!notes.contains(note)) {
        setState(() {
          notes.add(note);
          widget.onChanged(notes);
        });
      }
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }
}
