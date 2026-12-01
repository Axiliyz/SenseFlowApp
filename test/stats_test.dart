import 'package:fl_chart/fl_chart.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:senseflow/utils/stats.dart';

List<FlSpot> spots(List<double> ys) => [
  for (var i = 0; i < ys.length; i++) FlSpot(i.toDouble(), ys[i]),
];

void main() {
  test('HRV uses beat intervals in time order', () {
    // 60 и 75 уд/мин дают интервалы 1000 и 800 мс, соседние отличаются на 200 мс
    final s = Statistics.calculate(spots([60, 75, 60, 75]), pulse: true);
    expect(s.rmssd, closeTo(200, 1e-9));
    expect(s.sdnn, closeTo(100, 1e-9));
    expect(s.pnn50, 100);
  });

  test('HRV is not computed for non-pulse signals', () {
    final s = Statistics.calculate(spots([1200, 1300, 1250]));
    expect([s.sdnn, s.rmssd, s.pnn50], [0, 0, 0]);
  });

  test('trend follows time order, not sorted values', () {
    expect(Statistics.calculate(spots([80, 70, 60])).linearTrend, lessThan(0));
  });
}
