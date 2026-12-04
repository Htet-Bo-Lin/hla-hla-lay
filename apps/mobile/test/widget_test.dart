import 'package:flutter_test/flutter_test.dart';
import 'package:hla_hla_lay_mobile/main.dart';
// AppConstants is imported for future test expansion (test breadth documentation).
// ignore: unused_import
import 'package:hla_hla_lay_mobile/core/constants/app_constants.dart';

void main() {
  testWidgets('Hla Hla Lay app smoke test and Burmese branding verification', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const HlaHlaLayApp());

    // Verify brand name exists in Burmese
    expect(find.text('လှလှလေး'), findsOneWidget);
    expect(find.text('Hla Hla Lay Beauty'), findsOneWidget);

    // Verify MIMU townships section exists
    expect(find.text('မြို့နယ် တည်နေရာများ (MIMU Standard)'), findsOneWidget);

    // Verify explicit demonstration sample notice
    expect(find.textContaining('နမူနာသရုပ်ပြအချက်အလက်များသာ'), findsOneWidget);
  });
}
