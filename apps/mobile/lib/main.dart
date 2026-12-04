import 'package:flutter/material.dart';
import 'package:hla_hla_lay_mobile/core/theme/app_theme.dart';
import 'package:hla_hla_lay_mobile/core/constants/app_constants.dart';
import 'package:hla_hla_lay_mobile/models/artist_application.dart';
// These models are defined for Phase 3 feature screens. Suppress lint until used.
// ignore: unused_import
import 'package:hla_hla_lay_mobile/models/social_link.dart';
// ignore: unused_import
import 'package:hla_hla_lay_mobile/models/portfolio_photo.dart';
import 'package:hla_hla_lay_mobile/models/photo_consent.dart';

void main() {
  runApp(const HlaHlaLayApp());
}

class HlaHlaLayApp extends StatelessWidget {
  const HlaHlaLayApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: AppConstants.appName,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      home: const MainNavigationScreen(),
    );
  }
}

class MainNavigationScreen extends StatefulWidget {
  const MainNavigationScreen({super.key});

  @override
  State<MainNavigationScreen> createState() => _MainNavigationScreenState();
}

class _MainNavigationScreenState extends State<MainNavigationScreen> {
  int _currentIndex = 0;
  String _selectedTownshipPcode = '';
  String _selectedCategory = '';

  // ── Phase 2: Sample demo data for UI state ───────────────────────────────

  /// Sample artist application (demonstration only — not a real artist).
  final ArtistApplication _sampleApplication = ArtistApplication(
    id: 'app-demo-001',
    artistId: 'artist-demo-001',
    userId: 'user-demo-001',
    status: ApplicationStatus.pendingReview,
    fullName: 'မဆွေဆွေ (နမူနာ)',
    phoneNumber: '09-000-000-000',
    townshipNameMy: 'ဒဂုံမြို့နယ်',
    submittedAt: DateTime.now().subtract(const Duration(days: 2)),
    createdAt: DateTime.now().subtract(const Duration(days: 2)),
    isSample: true,
  );

  /// Sample pending photo consents (demonstration only).
  final List<PhotoConsent> _samplePendingConsents = [
    PhotoConsent(
      id: 'consent-demo-001',
      photoId: 'photo-demo-001',
      photoUrl: 'https://placeholder.example.com/sample-photo-1.jpg',
      artistId: 'artist-demo-001',
      artistName: 'မသိမ်သိမ် (နမူနာ) [Sample]',
      clientId: 'client-demo-001',
      clientName: 'နမူနာဖောက်သည် (Demonstration Client)',
      status: PhotoConsentStatus.pending,
      requestedAt: DateTime.now().subtract(const Duration(hours: 5)),
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            Container(
              width: 36,
              height: 36,
              decoration: const BoxDecoration(
                shape: BoxShape.circle,
                gradient: LinearGradient(
                  colors: [AppColors.goldPrimary, AppColors.roseMuted],
                ),
              ),
              child: const Icon(Icons.auto_awesome, color: Colors.white, size: 20),
            ),
            const SizedBox(width: 10),
            const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'လှလှလေး',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: AppColors.charcoal900,
                  ),
                ),
                Text(
                  'Hla Hla Lay Beauty',
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 1.2,
                    color: AppColors.goldDark,
                  ),
                ),
              ],
            ),
          ],
        ),
        actions: [
          Stack(
            children: [
              IconButton(
                icon: const Icon(Icons.notifications_none, color: AppColors.charcoal900),
                onPressed: () {
                  // Navigate to bookings/consent tab
                  setState(() => _currentIndex = 1);
                },
              ),
              // Pending consent badge
              if (_samplePendingConsents.isNotEmpty)
                Positioned(
                  right: 8,
                  top: 8,
                  child: Container(
                    padding: const EdgeInsets.all(4),
                    decoration: const BoxDecoration(
                      color: Color(0xFFDC2626),
                      shape: BoxShape.circle,
                    ),
                    child: Text(
                      '${_samplePendingConsents.length}',
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 9,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
            ],
          ),
        ],
      ),
      body: _buildCurrentTab(),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (index) => setState(() => _currentIndex = index),
        selectedItemColor: AppColors.goldPrimary,
        unselectedItemColor: AppColors.charcoal500,
        type: BottomNavigationBarType.fixed,
        selectedFontSize: 11,
        unselectedFontSize: 11,
        items: [
          const BottomNavigationBarItem(
            icon: Icon(Icons.explore_outlined),
            activeIcon: Icon(Icons.explore),
            label: 'ရှာဖွေမည်',
          ),
          BottomNavigationBarItem(
            icon: Badge(
              isLabelVisible: _samplePendingConsents.isNotEmpty,
              label: Text('${_samplePendingConsents.length}'),
              child: const Icon(Icons.calendar_today_outlined),
            ),
            activeIcon: Badge(
              isLabelVisible: _samplePendingConsents.isNotEmpty,
              label: Text('${_samplePendingConsents.length}'),
              child: const Icon(Icons.calendar_today),
            ),
            label: 'ရက်ချိန်းများ',
          ),
          const BottomNavigationBarItem(
            icon: Icon(Icons.business_center_outlined),
            activeIcon: Icon(Icons.business_center),
            label: 'လုပ်ငန်းခွင်',
          ),
          const BottomNavigationBarItem(
            icon: Icon(Icons.person_outline),
            activeIcon: Icon(Icons.person),
            label: 'အကောင့်',
          ),
        ],
      ),
    );
  }

  Widget _buildCurrentTab() {
    switch (_currentIndex) {
      case 0:
        return _buildDiscoveryTab();
      case 1:
        return _buildBookingsTab();
      case 2:
        return _buildWorkspaceTab();
      case 3:
      default:
        return _buildProfileTab();
    }
  }

  Widget _buildDiscoveryTab() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Explicit Demonstration Sample Notice Banner
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFFFFFBEB),
              border: Border.all(color: const Color(0xFFFCD34D)),
              borderRadius: BorderRadius.circular(12),
            ),
            child: const Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(Icons.info_outline, color: Color(0xFFB45309), size: 20),
                SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'သတိပေးချက်: ဤအချက်အလက်များသည် စနစ်စမ်းသပ်ရန် နမူနာသရုပ်ပြအချက်အလက်များသာ ဖြစ်ပါသည် (Demonstration Sample Data)',
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF92400E),
                      height: 1.5,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),

          // Search Bar
          TextField(
            decoration: InputDecoration(
              hintText: 'ပညာရှင်အမည် သို့မဟုတ် မိတ်ကပ်ပုံစံ ရှာဖွေပါ...',
              hintStyle: const TextStyle(fontSize: 13, color: AppColors.charcoal500),
              prefixIcon: const Icon(Icons.search, color: AppColors.goldPrimary),
              filled: true,
              fillColor: Colors.white,
              contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(14),
                borderSide: const BorderSide(color: AppColors.ivoryBorder),
              ),
              enabledBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(14),
                borderSide: const BorderSide(color: AppColors.ivoryBorder),
              ),
            ),
          ),
          const SizedBox(height: 16),

          // Official Myanmar MIMU Townships Filter Chips
          const Text(
            'မြို့နယ် တည်နေရာများ (MIMU Standard)',
            style: TextStyle(
              fontSize: 13,
              fontWeight: FontWeight.bold,
              color: AppColors.charcoal900,
            ),
          ),
          const SizedBox(height: 8),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                ChoiceChip(
                  label: const Text('အားလုံး'),
                  selected: _selectedTownshipPcode == '',
                  onSelected: (val) => setState(() => _selectedTownshipPcode = ''),
                  selectedColor: AppColors.goldPrimary,
                  labelStyle: TextStyle(
                    color: _selectedTownshipPcode == '' ? Colors.white : AppColors.charcoal900,
                    fontWeight: FontWeight.w600,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(width: 8),
                ...AppConstants.myanmarTownships.map((township) {
                  final isSelected = _selectedTownshipPcode == township['pcode'];
                  return Padding(
                    padding: const EdgeInsets.only(right: 8),
                    child: ChoiceChip(
                      label: Text(township['name_my']!),
                      selected: isSelected,
                      onSelected: (val) {
                        setState(() {
                          _selectedTownshipPcode = val ? township['pcode']! : '';
                        });
                      },
                      selectedColor: AppColors.goldPrimary,
                      labelStyle: TextStyle(
                        color: isSelected ? Colors.white : AppColors.charcoal900,
                        fontWeight: FontWeight.w600,
                        fontSize: 12,
                      ),
                    ),
                  );
                }),
              ],
            ),
          ),
          const SizedBox(height: 20),

          // Service Categories
          const Text(
            'မိတ်ကပ် ဝန်ဆောင်မှု ကဏ္ဍများ',
            style: TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.bold,
              color: AppColors.charcoal900,
            ),
          ),
          const SizedBox(height: 10),
          Row(
            children: AppConstants.serviceCategories.map((cat) {
              final isSelected = _selectedCategory == cat['id'];
              return Expanded(
                child: GestureDetector(
                  onTap: () {
                    setState(() {
                      _selectedCategory = isSelected ? '' : cat['id']!;
                    });
                  },
                  child: Container(
                    margin: const EdgeInsets.symmetric(horizontal: 4),
                    padding: const EdgeInsets.symmetric(vertical: 12),
                    decoration: BoxDecoration(
                      color: isSelected ? AppColors.goldPrimary : Colors.white,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: isSelected ? AppColors.goldPrimary : AppColors.ivoryBorder,
                      ),
                    ),
                    child: Column(
                      children: [
                        Icon(
                          cat['id'] == 'bridal'
                              ? Icons.favorite
                              : cat['id'] == 'traditional_wedding'
                              ? Icons.military_tech
                              : Icons.auto_awesome,
                          size: 20,
                          color: isSelected ? Colors.white : AppColors.goldPrimary,
                        ),
                        const SizedBox(height: 4),
                        Text(
                          cat['name_my']!,
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                            color: isSelected ? Colors.white : AppColors.charcoal900,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              );
            }).toList(),
          ),
          const SizedBox(height: 24),

          // Sample Artist Cards
          const Text(
            'မိတ်ကပ်ပညာရှင်များ (Sample Profiles)',
            style: TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.bold,
              color: AppColors.charcoal900,
            ),
          ),
          const SizedBox(height: 12),

          ...AppConstants.sampleArtists.map((artist) {
            return Card(
              margin: const EdgeInsets.only(bottom: 16),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Badge row
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                          decoration: BoxDecoration(
                            color: Colors.red.shade50,
                            borderRadius: BorderRadius.circular(6),
                            border: Border.all(color: Colors.red.shade200),
                          ),
                          child: Text(
                            artist['sample_notice_my'],
                            style: TextStyle(
                              fontSize: 10,
                              fontWeight: FontWeight.bold,
                              color: Colors.red.shade800,
                            ),
                          ),
                        ),
                        Row(
                          children: [
                            const Icon(Icons.star, color: Colors.amber, size: 16),
                            const SizedBox(width: 2),
                            Text(
                              '${artist['rating']}',
                              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12),
                            ),
                            Text(
                              ' (${artist['reviews']})',
                              style: const TextStyle(color: AppColors.charcoal500, fontSize: 11),
                            ),
                          ],
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),

                    // Artist Name
                    Text(
                      artist['business_name'],
                      style: const TextStyle(
                        fontSize: 15,
                        fontWeight: FontWeight.bold,
                        color: AppColors.charcoal900,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      artist['specialty'],
                      style: const TextStyle(fontSize: 12, color: AppColors.charcoal700),
                    ),
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        const Icon(Icons.location_on, size: 14, color: AppColors.goldDark),
                        const SizedBox(width: 4),
                        Text(
                          artist['township'],
                          style: const TextStyle(fontSize: 11, color: AppColors.charcoal500),
                        ),
                      ],
                    ),
                    const Divider(height: 24),

                    // Price & Action
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text(
                              'စတင်ကျသင့်ငွေ',
                              style: TextStyle(fontSize: 10, color: AppColors.charcoal500),
                            ),
                            Text(
                              '${(artist['starting_price_mmk'] as int).toString()} MMK',
                              style: const TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.bold,
                                color: AppColors.charcoal900,
                              ),
                            ),
                          ],
                        ),
                        ElevatedButton.icon(
                          onPressed: () {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(
                                content: Text('${artist['business_name']} သို့ ရက်ချိန်းတောင်းဆိုမှု အောင်မြင်ပါသည်'),
                                backgroundColor: AppColors.charcoal900,
                              ),
                            );
                          },
                          icon: const Icon(Icons.calendar_today, size: 14),
                          label: const Text('ရက်ချိန်း တောင်းဆိုမည်', style: TextStyle(fontSize: 12)),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _buildBookingsTab() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'ရက်ချိန်း မှတ်တမ်းများ',
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppColors.charcoal900),
          ),
          const SizedBox(height: 8),
          const Text(
            'သင်တောင်းဆိုထားသော ရက်ချိန်းအခြေအနေများကို ဤနေရာတွင် စောင့်ကြည့်နိုင်ပါသည်။',
            style: TextStyle(fontSize: 12, color: AppColors.charcoal500),
          ),
          const SizedBox(height: 20),

          // Phase 2: Photo Consent Inbox
          if (_samplePendingConsents.isNotEmpty) ...[
            Row(
              children: [
                Container(
                  width: 8,
                  height: 8,
                  decoration: const BoxDecoration(
                    color: Color(0xFFDC2626),
                    shape: BoxShape.circle,
                  ),
                ),
                const SizedBox(width: 6),
                Text(
                  'ဓာတ်ပုံသုံးခွင့်တောင်းဆိုမှု (${_samplePendingConsents.length})',
                  style: const TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.bold,
                    color: AppColors.charcoal900,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            ..._samplePendingConsents.map((consent) => _buildConsentCard(consent)),
            const SizedBox(height: 20),
          ],

          const Center(
            child: Column(
              children: [
                Icon(Icons.calendar_month, size: 48, color: AppColors.goldPrimary),
                SizedBox(height: 8),
                Text(
                  'ရက်ချိန်းများ မရှိသေးပါ',
                  style: TextStyle(fontSize: 13, color: AppColors.charcoal500),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// Builds a single photo consent request card.
  Widget _buildConsentCard(PhotoConsent consent) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFFECACA)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Privacy notice
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: const Color(0xFFFEF2F2),
              borderRadius: BorderRadius.circular(6),
              border: Border.all(color: const Color(0xFFFECACA)),
            ),
            child: const Text(
              '🔒 ကိုယ်ရေးကိုယ်တာ ဓာတ်ပုံသုံးခွင့် — နမူနာ (Sample)',
              style: TextStyle(fontSize: 10, fontWeight: FontWeight.bold, color: Color(0xFF991B1B)),
            ),
          ),
          const SizedBox(height: 10),
          Text(
            '${consent.artistName} မှ သင်၏ဓာတ်ပုံကို Portfolio တွင် ထည့်သွင်းခွင့်တောင်းဆိုသည်',
            style: const TextStyle(fontSize: 12, color: AppColors.charcoal700, height: 1.4),
          ),
          const SizedBox(height: 6),
          Text(
            consent.statusLabelMy,
            style: const TextStyle(fontSize: 11, color: AppColors.charcoal500),
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: OutlinedButton(
                  onPressed: () {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('ဓာတ်ပုံသုံးခွင့် ငြင်းပယ်ပြီး (Sample Demo)'),
                        backgroundColor: Color(0xFF991B1B),
                      ),
                    );
                  },
                  style: OutlinedButton.styleFrom(
                    foregroundColor: const Color(0xFFDC2626),
                    side: const BorderSide(color: Color(0xFFDC2626)),
                    padding: const EdgeInsets.symmetric(vertical: 8),
                  ),
                  child: const Text('ငြင်းပယ်မည်', style: TextStyle(fontSize: 11)),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: ElevatedButton(
                  onPressed: () {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('ဓာတ်ပုံသုံးခွင့် ပေးပြီး (Sample Demo)'),
                        backgroundColor: Color(0xFF16A34A),
                      ),
                    );
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF16A34A),
                    padding: const EdgeInsets.symmetric(vertical: 8),
                  ),
                  child: const Text('ခွင့်ပြုမည်', style: TextStyle(fontSize: 11, color: Colors.white)),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildWorkspaceTab() {
    // Phase 2: Show application status badge + placeholder workspace sections
    final Color statusColor = _sampleApplication.isApproved
        ? const Color(0xFF16A34A)
        : _sampleApplication.status == ApplicationStatus.pendingReview
            ? const Color(0xFFD97706)
            : const Color(0xFFDC2626);

    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Demonstration sample notice
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: const Color(0xFFFFFBEB),
              border: Border.all(color: const Color(0xFFFCD34D)),
              borderRadius: BorderRadius.circular(10),
            ),
            child: const Row(
              children: [
                Icon(Icons.info_outline, color: Color(0xFFB45309), size: 16),
                SizedBox(width: 6),
                Expanded(
                  child: Text(
                    'နမူနာ Artist Workspace — Demonstration Data Only',
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF92400E),
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),

          // Application Status Card
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.ivoryBorder),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text(
                      'လျောက်လွှာအခြေအနေ',
                      style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.bold,
                        color: AppColors.charcoal900,
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(
                        color: statusColor.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(20),
                        border: Border.all(color: statusColor.withValues(alpha: 0.4)),
                      ),
                      child: Text(
                        _sampleApplication.statusLabelMy(),
                        style: TextStyle(
                          fontSize: 11,
                          fontWeight: FontWeight.bold,
                          color: statusColor,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  _sampleApplication.fullName,
                  style: const TextStyle(
                    fontSize: 14,
                    color: AppColors.charcoal700,
                  ),
                ),
                if (_sampleApplication.townshipNameMy != null) ...[
                  const SizedBox(height: 4),
                  Row(
                    children: [
                      const Icon(Icons.location_on_outlined, size: 14, color: AppColors.goldDark),
                      const SizedBox(width: 4),
                      Text(
                        _sampleApplication.townshipNameMy!,
                        style: const TextStyle(fontSize: 12, color: AppColors.charcoal500),
                      ),
                    ],
                  ),
                ],
              ],
            ),
          ),
          const SizedBox(height: 16),

          // Social Links placeholder
          _buildPhase2Section(
            icon: Icons.link,
            titleMy: 'ဆိုရှယ်မီဒီယာ လင့်ခ်များ',
            subtitleMy: 'Instagram, Facebook, TikTok နှင့် အခြားလင့်ခ်များ ထည့်ပါ',
          ),
          const SizedBox(height: 12),

          // Portfolio placeholder
          _buildPhase2Section(
            icon: Icons.photo_library_outlined,
            titleMy: 'ပိုတ်ဖိုးလီယိုဓာတ်ပုံများ',
            subtitleMy: 'မိတ်ကပ်ရလဒ်ဓာတ်ပုံများ ထည့်သွင်းပြင်ဆင်ပါ',
          ),
          const SizedBox(height: 12),

          // Incoming bookings placeholder
          _buildPhase2Section(
            icon: Icons.inbox_outlined,
            titleMy: 'ဝင်ရောက်သည့် ရက်ချိန်းတောင်းဆိုမှုများ',
            subtitleMy: 'လက်ခံ / ငြင်းပယ် ဆုံးဖြတ်ပါ',
          ),
          const SizedBox(height: 12),

          // AI Assistant banner
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [Color(0xFF1E1E2E), Color(0xFF2D1B69)],
              ),
              borderRadius: BorderRadius.circular(14),
            ),
            child: const Row(
              children: [
                Icon(Icons.smart_toy_outlined, color: Colors.white70, size: 28),
                SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'AI Personal Assistant (အနာဂတ်အင်္ဂါရပ်)',
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      ),
                      SizedBox(height: 4),
                      Text(
                        'ဗမာစကားနှင့် အင်္ဂလိပ်ဘာသာ နှစ်ခုလုံး နားလည်သော AI လက်ထောက် (မကြာမီ)',
                        style: TextStyle(fontSize: 11, color: Colors.white60, height: 1.4),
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

  /// Reusable placeholder section card for Phase 2 workspace features.
  Widget _buildPhase2Section({
    required IconData icon,
    required String titleMy,
    required String subtitleMy,
  }) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: AppColors.ivoryBorder),
      ),
      child: Row(
        children: [
          Icon(icon, color: AppColors.goldPrimary, size: 24),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  titleMy,
                  style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.bold,
                    color: AppColors.charcoal900,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  subtitleMy,
                  style: const TextStyle(fontSize: 11, color: AppColors.charcoal500),
                ),
              ],
            ),
          ),
          const Icon(Icons.chevron_right, color: AppColors.charcoal500),
        ],
      ),
    );
  }

  Widget _buildProfileTab() {
    return const Center(
      child: Padding(
        padding: EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.account_circle, size: 48, color: AppColors.goldPrimary),
            SizedBox(height: 12),
            Text(
              'အကောင့်နှင့် ဘာသာစကား ဆက်တင်များ',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            SizedBox(height: 6),
            Text(
              'ဗမာစာ (Burmese Default) | MMK Currency | Asia/Yangon',
              style: TextStyle(fontSize: 12, color: AppColors.charcoal500),
            ),
          ],
        ),
      ),
    );
  }
}
