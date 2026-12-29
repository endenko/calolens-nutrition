import 'package:calolens/main.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('CaloLens app shell renders splash title and slogan', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: CaloLensApp()));
    expect(find.text('CaloLens'), findsOneWidget);
    expect(find.text('Chụp món ăn, hiểu dinh dưỡng.'), findsOneWidget);
  });
}
