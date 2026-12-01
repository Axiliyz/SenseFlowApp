import 'package:fl_chart/fl_chart.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:senseflow/utils/stats.dart';

void main() {
  test('empty series gives zero statistics', () {
    final s = Statistics.calculate(const []);
    expect(s.mean, 0);
    expect(s.outliers, isEmpty);
  });

  test('basic statistics of a known series', () {
    final data =
        [1.0, 2.0, 3.0, 4.0, 5.0]
            .asMap()
            .entries
            .map((e) => FlSpot(e.key.toDouble(), e.value))
            .toList();
    final s = Statistics.calculate(data);
    expect(s.mean, 3);
    expect(s.median, 3);
    expect(s.min, 1);
    expect(s.max, 5);
    expect(s.range, 4);
  });
}
