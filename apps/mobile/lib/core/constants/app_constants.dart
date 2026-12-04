/// Official Myanmar Administrative Constants & Explicit Demonstration Data
class AppConstants {
  static const String appName = 'Hla Hla Lay (လှလှလေး)';
  static const String appTagline = 'မြန်မာ့ထိပ်တန်း မိတ်ကပ်ပညာရှင်များ စုစည်းရာ';
  static const String defaultLocale = 'my';
  static const String secondaryLocale = 'en';
  static const String defaultCurrency = 'MMK';
  static const String timezone = 'Asia/Yangon';

  // Verifiable MIMU Administrative Townships
  static const List<Map<String, String>> myanmarTownships = [
    {
      'pcode': 'MMR013006',
      'name_my': 'ဗဟန်း',
      'name_en': 'Bahan',
      'region_my': 'ရန်ကုန်တိုင်းဒေသကြီး',
    },
    {
      'pcode': 'MMR013007',
      'name_my': 'ဒဂုံ',
      'name_en': 'Dagon',
      'region_my': 'ရန်ကုန်တိုင်းဒေသကြီး',
    },
    {
      'pcode': 'MMR013009',
      'name_my': 'ကမာရွတ်',
      'name_en': 'Kamayut',
      'region_my': 'ရန်ကုန်တိုင်းဒေသကြီး',
    },
    {
      'pcode': 'MMR013014',
      'name_my': 'စမ်းချောင်း',
      'name_en': 'Sanchaung',
      'region_my': 'ရန်ကုန်တိုင်းဒေသကြီး',
    },
    {
      'pcode': 'MMR004001',
      'name_my': 'ချမ်းအေးသာစံ',
      'name_en': 'Chanayethazan',
      'region_my': 'မန္တလေးတိုင်းဒေသကြီး',
    },
    {
      'pcode': 'MMR018001',
      'name_my': 'ဇမ္ဗူသီရိ',
      'name_en': 'Zabuthiri',
      'region_my': 'နေပြည်တော်',
    },
    {
      'pcode': 'MMR014001',
      'name_my': 'တောင်ကြီး',
      'name_en': 'Taunggyi',
      'region_my': 'ရှမ်းပြည်နယ်',
    },
  ];

  // Standard Categories
  static const List<Map<String, String>> serviceCategories = [
    {'id': 'bridal', 'name_my': 'သတို့သမီး မိတ်ကပ်', 'name_en': 'Bridal'},
    {'id': 'traditional_wedding', 'name_my': 'ရိုးရာ မင်္ဂလာဆောင်', 'name_en': 'Traditional'},
    {'id': 'event_party', 'name_my': 'ပွဲတက် မိတ်ကပ်', 'name_en': 'Event Glam'},
    {'id': 'photoshoot', 'name_my': 'ဓာတ်ပုံရိုက် / ဖက်ရှင်', 'name_en': 'Photoshoot'},
  ];

  // Explicit Demonstration Sample Artists
  static const List<Map<String, dynamic>> sampleArtists = [
    {
      'id': 'a1',
      'business_name': 'မေသူအောင် (May Thu Aung Bridal Glam)',
      'township': 'ဗဟန်း၊ ရန်ကုန်',
      'rating': 4.95,
      'reviews': 42,
      'starting_price_mmk': 250000,
      'is_sample': true, // STRICT DEMONSTRATION FLAG
      'sample_notice_my': 'နမူနာ သရုပ်ပြ ပရိုဖိုင် (Sample Profile)',
      'specialty': 'သတို့သမီး နှင့် ရိုးရာမင်္ဂလာဆောင် မိတ်ကပ်',
    },
    {
      'id': 'a2',
      'business_name': 'ဖြိုးဝေယံ (Phyo Wai Yan Beauty Studio)',
      'township': 'ကမာရွတ်၊ ရန်ကုန်',
      'rating': 4.88,
      'reviews': 36,
      'starting_price_mmk': 150000,
      'is_sample': true, // STRICT DEMONSTRATION FLAG
      'sample_notice_my': 'နမူနာ သရုပ်ပြ ပရိုဖိုင် (Sample Profile)',
      'specialty': 'ဖက်ရှင်ဓာတ်ပုံရိုက် နှင့် ညနေခင်းပွဲတက် မိတ်ကပ်',
    },
    {
      'id': 'a3',
      'business_name': 'နန်းခင်ဇေယျာ (Nang Khin Zayar - Mandalay)',
      'township': 'ချမ်းအေးသာစံ၊ မန္တလေး',
      'rating': 4.98,
      'reviews': 64,
      'starting_price_mmk': 200000,
      'is_sample': true, // STRICT DEMONSTRATION FLAG
      'sample_notice_my': 'နမူနာ သရုပ်ပြ ပရိုဖိုင် (Sample Profile)',
      'specialty': 'မန္တလေးရိုးရာ နန်းတွင်းမင်္ဂလာ မိတ်ကပ်',
    },
  ];
}
