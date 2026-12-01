import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

const double _maxZoom = 20;

/// Горизонтальный зум для длинных сессий. Щипком масштабируется только на телефоне:
/// на компьютере колесо мыши над графиком иначе перестаёт прокручивать страницу.
FlTransformationConfig chartZoomConfig(TransformationController controller) =>
    FlTransformationConfig(
      scaleAxis: FlScaleAxis.horizontal,
      minScale: 1,
      maxScale: _maxZoom,
      scaleEnabled:
          defaultTargetPlatform == TargetPlatform.android ||
          defaultTargetPlatform == TargetPlatform.iOS,
      transformationController: controller,
    );

/// Кнопки «отдалить / приблизить / весь график». [chartKey] висит на области графика,
/// по её ширине зум держит в центре то, что видно сейчас.
class ChartZoomButtons extends StatelessWidget {
  final TransformationController controller;
  final GlobalKey chartKey;
  const ChartZoomButtons({
    super.key,
    required this.controller,
    required this.chartKey,
  });

  void _zoom(double factor) {
    final m = controller.value;
    final cur = m.entry(0, 0);
    final next = (cur * factor).clamp(1.0, _maxZoom).toDouble();
    final w = chartKey.currentContext?.size?.width ?? 0;
    final c = w / 2;
    final tx =
        (c - (c - m.entry(0, 3)) * next / cur)
            .clamp(w - w * next, 0.0)
            .toDouble();
    controller.value =
        Matrix4.identity()
          ..setEntry(0, 0, next)
          ..setEntry(0, 3, tx);
  }

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<Matrix4>(
      valueListenable: controller,
      builder: (context, m, _) {
        final scale = m.entry(0, 0);
        return Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            IconButton(
              tooltip: 'Отдалить',
              visualDensity: VisualDensity.compact,
              icon: const Icon(Icons.zoom_out, size: 18),
              onPressed: scale > 1 ? () => _zoom(0.5) : null,
            ),
            IconButton(
              tooltip: 'Приблизить',
              visualDensity: VisualDensity.compact,
              icon: const Icon(Icons.zoom_in, size: 18),
              onPressed: scale < _maxZoom ? () => _zoom(2) : null,
            ),
            if (scale > 1)
              IconButton(
                tooltip: 'Весь график',
                visualDensity: VisualDensity.compact,
                icon: const Icon(Icons.fit_screen_outlined, size: 18),
                onPressed: () => controller.value = Matrix4.identity(),
              ),
          ],
        );
      },
    );
  }
}
