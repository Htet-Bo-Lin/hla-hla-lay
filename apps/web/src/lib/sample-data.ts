import {
  PortfolioCategory,
  SocialLink,
  PortfolioPhoto,
  PhotoConsent,
  ArtistApplication,
  AuditLog,
} from "./api";

export interface LocationItem {
  pcode: string;
  name_my: string;
  name_en: string;
  region_pcode: string;
  region_my: string;
  region_en: string;
}

export interface ServiceItem {
  id: string;
  category_id: string;
  title_my: string;
  title_en: string;
  price_mmk: number;
  duration_minutes: number;
  includes_hair: boolean;
}

export interface ArtistProfile {
  id: string;
  business_name: string;
  slug: string;
  status: "APPROVED" | "PENDING_REVIEW" | "NEEDS_MORE_INFORMATION" | "REJECTED" | "SUSPENDED";
  bio_my: string;
  bio_en: string;
  experience_years: number;
  township_pcode: string;
  township_name_my: string;
  township_name_en: string;
  region_name_my: string;
  region_name_en: string;
  studio_address: string;
  cover_photo_url?: string;
  travels_to_client: boolean;
  is_verified: boolean;
  is_sample: boolean; // STRICT RULE: Must be true for demo data
  sample_notice_my: string;
  rating_average: number;
  total_reviews: number;
  starting_price_mmk: number;
  avatar_url: string;
  services: ServiceItem[];
  social_links: SocialLink[];
  portfolio: PortfolioPhoto[];
}

export interface BookingItem {
  id: string;
  client_name: string;
  client_phone: string;
  artist_id: string;
  artist_name: string;
  service_id: string;
  service_title: string;
  appointment_date: string;
  start_time: string;
  status: "REQUESTED" | "ACCEPTED" | "REJECTED" | "CONFIRMED";
  total_amount_mmk: number;
  venue_type: "STUDIO" | "CLIENT_VENUE";
  venue_address: string;
  client_notes: string;
  artist_response?: string;
}

// 1. Official Myanmar Administrative Locations (MIMU Standard)
export const MYANMAR_LOCATIONS: LocationItem[] = [
  {
    pcode: "MMR013006",
    name_my: "ဗဟန်း",
    name_en: "Bahan",
    region_pcode: "MMR013",
    region_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_en: "Yangon Region",
  },
  {
    pcode: "MMR013007",
    name_my: "ဒဂုံ",
    name_en: "Dagon",
    region_pcode: "MMR013",
    region_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_en: "Yangon Region",
  },
  {
    pcode: "MMR013009",
    name_my: "ကမာရွတ်",
    name_en: "Kamayut",
    region_pcode: "MMR013",
    region_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_en: "Yangon Region",
  },
  {
    pcode: "MMR013014",
    name_my: "စမ်းချောင်း",
    name_en: "Sanchaung",
    region_pcode: "MMR013",
    region_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_en: "Yangon Region",
  },
  {
    pcode: "MMR004001",
    name_my: "ချမ်းအေးသာစံ",
    name_en: "Chanayethazan",
    region_pcode: "MMR004",
    region_my: "မန္တလေးတိုင်းဒေသကြီး",
    region_en: "Mandalay Region",
  },
  {
    pcode: "MMR004003",
    name_my: "မဟာအောင်မြေ",
    name_en: "Mahaaungmyay",
    region_pcode: "MMR004",
    region_my: "မန္တလေးတိုင်းဒေသကြီး",
    region_en: "Mandalay Region",
  },
  {
    pcode: "MMR018001",
    name_my: "ဇမ္ဗူသီရိ",
    name_en: "Zabuthiri",
    region_pcode: "MMR018",
    region_my: "နေပြည်တော် ပြည်ထောင်စုနယ်မြေ",
    region_en: "Naypyitaw Union Territory",
  },
  {
    pcode: "MMR014001",
    name_my: "တောင်ကြီး",
    name_en: "Taunggyi",
    region_pcode: "MMR014",
    region_my: "ရှမ်းပြည်နယ်",
    region_en: "Shan State",
  },
];

// 2. Canonical 10 Portfolio Categories
export const CANONICAL_PORTFOLIO_CATEGORIES: PortfolioCategory[] = [
  {
    id: "bridal",
    name_my: "သတို့သမီး မိတ်ကပ်",
    name_en: "Bridal Makeup",
    description_my: "မင်္ဂလာအခမ်းအနားကြီးများအတွက် သတို့သမီး အလှပြင်ဆင်မှု",
    description_en: "Luxury bridal hair and makeup artistry for wedding ceremonies",
    sort_order: 1,
  },
  {
    id: "pre_wedding",
    name_my: "မင်္ဂလာဦးဓာတ်ပုံရိုက် မိတ်ကပ်",
    name_en: "Pre-Wedding Makeup",
    description_my: "မင်္ဂလာမတိုင်မီ စတူဒီယိုနှင့် အပြင်ထွက် ဓာတ်ပုံရိုက် မိတ်ကပ်",
    description_en: "Pre-wedding studio and outdoor photoshoot beauty",
    sort_order: 2,
  },
  {
    id: "engagement",
    name_my: "စေ့စပ်ပွဲ မိတ်ကပ်",
    name_en: "Engagement Makeup",
    description_my: "စေ့စပ်မင်္ဂလာ အခမ်းအနားများအတွက် သေသပ်လှပသော မိတ်ကပ်",
    description_en: "Classic engagement and betrothal styling",
    sort_order: 3,
  },
  {
    id: "party",
    name_my: "ပွဲတက် မိတ်ကပ်",
    name_en: "Party Makeup",
    description_my: "ညစာစားပွဲနှင့် ပါတီပွဲတက် အလှမိတ်ကပ်",
    description_en: "Glamorous party and evening makeup",
    sort_order: 4,
  },
  {
    id: "natural",
    name_my: "သဘာဝ မိတ်ကပ်",
    name_en: "Natural Makeup",
    description_my: "သဘာဝဆန်ဆန် နေ့စဉ်နှင့် ပေါ့ပေါ့ပါးပါး အလှ",
    description_en: "Fresh, natural and everyday glow",
    sort_order: 5,
  },
  {
    id: "soft_glam",
    name_my: "ဆော့ဖ်ဂလမ် မိတ်ကပ်",
    name_en: "Soft Glam",
    description_my: "နူးညံ့ညင်သာပြီး ဆွဲဆောင်မှုရှိသော ဆော့ဖ်ဂလမ် မိတ်ကပ်",
    description_en: "Refined soft glam for modern elegance",
    sort_order: 6,
  },
  {
    id: "traditional",
    name_my: "မြန်မာ့ရိုးရာ မိတ်ကပ်",
    name_en: "Traditional Makeup",
    description_my: "မြန်မာ့ရိုးရာ မင်္ဂလာဝတ်စုံနှင့် လိုက်ဖက်သော မိတ်ကပ်နှင့် ဆံထုံး",
    description_en: "Authentic Myanmar traditional hair and makeup",
    sort_order: 7,
  },
  {
    id: "editorial",
    name_my: "ဖက်ရှင်ဓာတ်ပုံရိုက် မိတ်ကပ်",
    name_en: "Editorial Makeup",
    description_my: "မဂ္ဂဇင်းနှင့် ဖက်ရှင် ရှိုးပွဲများအတွက် ထင်ပေါ်သော မိတ်ကပ်",
    description_en: "High-fashion and magazine photoshoot artistry",
    sort_order: 8,
  },
  {
    id: "graduation",
    name_my: "ဘွဲ့နှင်းသဘင် မိတ်ကပ်",
    name_en: "Graduation Makeup",
    description_my: "ဘွဲ့ယူအခမ်းအနားနှင့် အမှတ်တရ ဓာတ်ပုံရိုက် မိတ်ကပ်",
    description_en: "Polished and memorable graduation ceremony glow",
    sort_order: 9,
  },
  {
    id: "other",
    name_my: "အခြား အလှဆင်ခြင်း",
    name_en: "Other Artistry",
    description_my: "အထူးပြုပြင်ဆင်မှုများနှင့် စိတ်ကြိုက် အနုပညာမိတ်ကပ်များ",
    description_en: "Special effects, body paint, and custom styling",
    sort_order: 10,
  },
];

// Service categories for discovery search
export const SERVICE_CATEGORIES = [
  {
    id: "bridal",
    name_my: "သတို့သမီး မိတ်ကပ်",
    name_en: "Bridal Makeup",
    description_my: "မင်္ဂလာနံနက်ခင်းနှင့် ညနေခင်း ဧည့်ခံပွဲအတွက် ပြည့်စုံသော အလှ",
    description_en: "Flawless long-lasting bridal beauty and hair styling",
    icon_name: "heart",
    sort_order: 1,
    count_label: "ပညာရှင် ၁၈ ဦး",
  },
  {
    id: "traditional_wedding",
    name_my: "ရိုးရာ မင်္ဂလာဆောင်",
    name_en: "Traditional Myanmar Wedding",
    description_my: "မြန်မာ့ရိုးရာ မင်္ဂလာဝတ်စုံနှင့် အထူးလိုက်ဖက်ညီသော မိတ်ကပ်နှင့် ဆံထုံးဒီဇိုင်း",
    description_en: "Authentic Myanmar traditional wedding makeup and classic floral hair arrangement",
    icon_name: "crown",
    sort_order: 2,
    count_label: "ပညာရှင် ၁၄ ဦး",
  },
  {
    id: "event_party",
    name_my: "ပွဲတက် မိတ်ကပ်",
    name_en: "Event & Evening Glam",
    description_my: "ညစာစားပွဲ၊ မွေးနေ့ပွဲနှင့် အခမ်းအနားပွဲများအတွက် ထင်ပေါ်လှပသော မိတ်ကပ်",
    description_en: "Sophisticated evening glam for galas, dinners, and special occasions",
    icon_name: "sparkles",
    sort_order: 3,
    count_label: "ပညာရှင် ၂၂ ဦး",
  },
  {
    id: "photoshoot",
    name_my: "ဓာတ်ပုံရိုက် / ဖက်ရှင်",
    name_en: "Photoshoot & Editorial",
    description_my: "ကင်မရာနှင့် အလင်းအမှောင်တွင် အပြစ်အနာအဆာကင်းစင်သော စတူဒီယို မိတ်ကပ်",
    description_en: "High-definition flawless finish optimized for professional camera lenses",
    icon_name: "camera",
    sort_order: 4,
    count_label: "ပညာရှင် ၁၆ ဦး",
  },
  {
    id: "daily_glam",
    name_my: "နေ့စဉ်လှပ သဘာဝမိတ်ကပ်",
    name_en: "Natural & Daily Glow",
    description_my: "ပေါ့ပါးလန်းဆန်းပြီး သဘာဝအတိုင်းလှပစေသော အလှမိတ်ကပ်",
    description_en: "Lightweight, radiant natural glow for day engagements and casual events",
    icon_name: "sun",
    sort_order: 5,
    count_label: "ပညာရှင် ၁၀ ဦး",
  },
  {
    id: "masterclass",
    name_my: "မိတ်ကပ်သင်တန်း",
    name_en: "Masterclass & Training",
    description_my: "မိတ်ကပ်အခြေခံမှ ပရော်ဖက်ရှင်နယ်အဆင့်အထိ သီးသန့်လေ့ကျင့်သင်ကြားပေးခြင်း",
    description_en: "One-on-one professional beauty mentorship and technique masterclasses",
    icon_name: "book-open",
    sort_order: 6,
    count_label: "ပညာရှင် ၈ ဦး",
  },
];

// 3. Strictly Labeled Demonstration Sample Artists (All APPROVED for discovery)
export const SAMPLE_ARTISTS: ArtistProfile[] = [
  {
    id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    business_name: "မေသူအောင် (May Thu Aung Bridal Glam)",
    slug: "may-thu-aung-bridal",
    status: "APPROVED",
    bio_my: "သတို့သမီး မိတ်ကပ်နှင့် ရိုးရာမင်္ဂလာဝတ်စုံ အလှပြင်ဆင်မှုတွင် (၈) နှစ်ကျော် အတွေ့အကြုံရှိပြီး သဘာဝကျကျ ထင်ပေါ်လှပစေသော လက်ရာများ ဖန်တီးပေးပါသည်။",
    bio_en: "Over 8 years experience specializing in modern bridal and traditional Myanmar wedding elegance.",
    experience_years: 8,
    township_pcode: "MMR013006",
    township_name_my: "ဗဟန်း",
    township_name_en: "Bahan",
    region_name_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_name_en: "Yangon Region",
    studio_address: "အမှတ် (၄၅)၊ ဆရာစံလမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်",
    cover_photo_url: "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1200&q=80",
    travels_to_client: true,
    is_verified: true,
    is_sample: true, // STRICT DEMONSTRATION FLAG
    sample_notice_my: "ဤပရိုဖိုင်သည် စနစ်စမ်းသပ်ရန် နမူနာသရုပ်ပြအချက်အလက် ဖြစ်ပါသည် (Sample Data)",
    rating_average: 4.95,
    total_reviews: 42,
    starting_price_mmk: 250000,
    avatar_url: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=400&q=80",
    social_links: [
      {
        id: "soc-001",
        artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        platform: "INSTAGRAM",
        url: "https://instagram.com/maythu_bridal",
        display_name: "@maythu_bridal",
        is_verified: false, // Rule: Default False
        sort_order: 1,
      },
      {
        id: "soc-002",
        artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        platform: "FACEBOOK",
        url: "https://facebook.com/maythuaungbridal",
        display_name: "May Thu Aung Bridal Glam",
        is_verified: false,
        sort_order: 2,
      },
      {
        id: "soc-003",
        artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        platform: "TIKTOK",
        url: "https://tiktok.com/@maythu_glam",
        display_name: "@maythu_glam",
        is_verified: false,
        sort_order: 3,
      },
    ],
    services: [
      {
        id: "s1111111-1111-1111-1111-111111111111",
        category_id: "bridal",
        title_my: "သတို့သမီး အထူးအလှပြင်ဆင်မှု (မိတ်ကပ် + ဆံထုံး)",
        title_en: "Signature Bridal Package (Hair & Makeup)",
        price_mmk: 450000,
        duration_minutes: 180,
        includes_hair: true,
      },
      {
        id: "s1111111-1111-1111-1111-111111111112",
        category_id: "traditional_wedding",
        title_my: "မြန်မာ့ရိုးရာ မင်္ဂလာဆောင် သီးသန့်အလှဆင်ခြင်း",
        title_en: "Authentic Myanmar Traditional Wedding Package",
        price_mmk: 380000,
        duration_minutes: 150,
        includes_hair: true,
      },
      {
        id: "s1111111-1111-1111-1111-111111111113",
        category_id: "event_party",
        title_my: "ပွဲတက် အလှမိတ်ကပ်နှင့် ဆံပင်ဒီဇိုင်း",
        title_en: "Evening Glam & Gala Hair",
        price_mmk: 180000,
        duration_minutes: 90,
        includes_hair: true,
      },
    ],
    portfolio: [
      {
        id: "p-001",
        artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        category_id: "bridal",
        media_url: "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=800&q=80",
        thumbnail_url: null,
        caption_my: "သတို့သမီး မင်္ဂလာဦးနံနက်ခင်း ရွှေရောင်လွှမ်းအလှ [Sample]",
        caption_en: "Bridal Morning Glow [Sample]",
        service_tags: "Bridal, Hair, Gold Glow",
        is_client_photo: true,
        client_id: "u-client-001",
        booking_id: "demo-book-001",
        is_public: true, // Explicitly approved by client
        is_featured: true,
        sort_order: 1,
        consent_status: "APPROVED",
        created_at: "2026-11-01T10:00:00Z",
      },
      {
        id: "p-002",
        artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        category_id: "traditional",
        media_url: "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80",
        thumbnail_url: null,
        caption_my: "မြန်မာ့ရိုးရာ ပန်းချီဆန်သော ဆံထုံးအလှ [Sample]",
        caption_en: "Classic Myanmar Traditional Updo [Sample]",
        service_tags: "Traditional, Hair Ornament",
        is_client_photo: false,
        client_id: null,
        booking_id: null,
        is_public: true,
        is_featured: false,
        sort_order: 2,
        consent_status: null,
        created_at: "2026-11-02T10:00:00Z",
      },
    ],
  },
  {
    id: "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
    business_name: "ဖြိုးဝေယံ (Phyo Wai Yan Beauty Studio)",
    slug: "phyo-wai-yan-studio",
    status: "APPROVED",
    bio_my: "ဖက်ရှင်ဓာတ်ပုံရိုက်၊ မော်ဒယ်ရှိုးနှင့် ညနေခင်းပွဲတက် အဆင့်မြင့်မိတ်ကပ်များတွင် ကျွမ်းကျင်သော မိတ်ကပ်ဖန်တီးရှင်။",
    bio_en: "Celebrity stylist and high-fashion editorial makeup artist in Kamayut.",
    experience_years: 6,
    township_pcode: "MMR013009",
    township_name_my: "ကမာရွတ်",
    township_name_en: "Kamayut",
    region_name_my: "ရန်ကုန်တိုင်းဒေသကြီး",
    region_name_en: "Yangon Region",
    studio_address: "လှည်းတန်းလမ်းမကြီး၊ ကမာရွတ်မြို့နယ်၊ ရန်ကုန်",
    cover_photo_url: "https://images.unsplash.com/photo-1512496015851-a90fb38ba796?auto=format&fit=crop&w=1200&q=80",
    travels_to_client: true,
    is_verified: true,
    is_sample: true, // STRICT DEMONSTRATION FLAG
    sample_notice_my: "ဤပရိုဖိုင်သည် စနစ်စမ်းသပ်ရန် နမူနာသရုပ်ပြအချက်အလက် ဖြစ်ပါသည် (Sample Data)",
    rating_average: 4.88,
    total_reviews: 36,
    starting_price_mmk: 150000,
    avatar_url: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80",
    social_links: [
      {
        id: "soc-004",
        artist_id: "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
        platform: "INSTAGRAM",
        url: "https://instagram.com/phyowaiyan_studio",
        display_name: "@phyowaiyan_studio",
        is_verified: false,
        sort_order: 1,
      },
    ],
    services: [
      {
        id: "s2222222-2222-2222-2222-222222222221",
        category_id: "photoshoot",
        title_my: "ဖက်ရှင် / စတူဒီယို ဓာတ်ပုံရိုက် မိတ်ကပ်",
        title_en: "High-Definition Editorial Photoshoot Makeup",
        price_mmk: 220000,
        duration_minutes: 100,
        includes_hair: true,
      },
      {
        id: "s2222222-2222-2222-2222-222222222222",
        category_id: "event_party",
        title_my: "ညစာစားပွဲနှင့် ပါတီပွဲတက် မိတ်ကပ်",
        title_en: "Gala Party & Red Carpet Look",
        price_mmk: 150000,
        duration_minutes: 75,
        includes_hair: true,
      },
    ],
    portfolio: [
      {
        id: "p-003",
        artist_id: "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
        category_id: "editorial",
        media_url: "https://images.unsplash.com/photo-1512496015851-a90fb38ba796?auto=format&fit=crop&w=800&q=80",
        thumbnail_url: null,
        caption_my: "ခေတ်မီ အလင်းအမှောင် ကင်မရာမိတ်ကပ် [Sample]",
        caption_en: "Camera Ready Editorial Glam [Sample]",
        service_tags: "Editorial, Flash, Runway",
        is_client_photo: false,
        client_id: null,
        booking_id: null,
        is_public: true,
        is_featured: true,
        sort_order: 1,
        consent_status: null,
        created_at: "2026-11-03T10:00:00Z",
      },
    ],
  },
  {
    id: "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
    business_name: "နန်းခင်ဇေယျာ (Nang Khin Zayar - Mandalay Heritage)",
    slug: "nang-khin-zayar-mandalay",
    status: "APPROVED",
    bio_my: "မန္တလေးမြို့တော်၏ ယဉ်ကျေးမှုအမွေအနှစ်နှင့် လိုက်ဖက်သော ရှေးရိုးရာ မင်္ဂလာမိတ်ကပ်နှင့် ခေတ်ပေါ်မိတ်ကပ် ပေါင်းစပ်ဖန်တီးမှု။",
    bio_en: "Mandalay-based traditional royal court wedding styling and modern bridal glow.",
    experience_years: 10,
    township_pcode: "MMR004001",
    township_name_my: "ချမ်းအေးသာစံ",
    township_name_en: "Chanayethazan",
    region_name_my: "မန္တလေးတိုင်းဒေသကြီး",
    region_name_en: "Mandalay Region",
    studio_address: "၇၃ လမ်း၊ ချမ်းအေးသာစံမြို့နယ်၊ မန္တလေး",
    cover_photo_url: "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=1200&q=80",
    travels_to_client: true,
    is_verified: true,
    is_sample: true, // STRICT DEMONSTRATION FLAG
    sample_notice_my: "ဤပရိုဖိုင်သည် စနစ်စမ်းသပ်ရန် နမူနာသရုပ်ပြအချက်အလက် ဖြစ်ပါသည် (Sample Data)",
    rating_average: 4.98,
    total_reviews: 64,
    starting_price_mmk: 200000,
    avatar_url: "https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=400&q=80",
    social_links: [
      {
        id: "soc-005",
        artist_id: "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
        platform: "FACEBOOK",
        url: "https://facebook.com/nangkhinglam",
        display_name: "Nang Khin Zayar Artistry",
        is_verified: false,
        sort_order: 1,
      },
    ],
    services: [
      {
        id: "s3333333-3333-3333-3333-333333333331",
        category_id: "bridal",
        title_my: "မန္တလေးရိုးရာ နန်းတွင်းမင်္ဂလာဝတ်စုံ အလှပြင်ဆင်မှု",
        title_en: "Mandalay Royal Court Heritage Bridal Styling",
        price_mmk: 500000,
        duration_minutes: 200,
        includes_hair: true,
      },
      {
        id: "s3333333-3333-3333-3333-333333333332",
        category_id: "traditional_wedding",
        title_my: "မြန်မာ့ရိုးရာ မင်္ဂလာဆောင် သီးသန့်အလှဆင်ခြင်း",
        title_en: "Traditional Myanmar Wedding Styling",
        price_mmk: 400000,
        duration_minutes: 180,
        includes_hair: true,
      },
    ],
    portfolio: [
      {
        id: "p-004",
        artist_id: "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
        category_id: "traditional",
        media_url: "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=800&q=80",
        thumbnail_url: null,
        caption_my: "နန်းတွင်းမြန်မာ့ရိုးရာ သတို့သမီး အလှ [Sample]",
        caption_en: "Royal Court Heritage Bride [Sample]",
        service_tags: "Traditional, Mandalay Court",
        is_client_photo: false,
        client_id: null,
        booking_id: null,
        is_public: true,
        is_featured: true,
        sort_order: 1,
        consent_status: null,
        created_at: "2026-11-04T10:00:00Z",
      },
    ],
  },
];

// 4. Sample Bookings for Artist Workspace
export const INITIAL_DEMO_BOOKINGS: BookingItem[] = [
  {
    id: "demo-book-001",
    client_name: "မစုမြတ်နိုး (Su Myat Noe)",
    client_phone: "09420001122",
    artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    artist_name: "မေသူအောင် (May Thu Aung Bridal Glam)",
    service_id: "s1111111-1111-1111-1111-111111111111",
    service_title: "သတို့သမီး အထူးအလှပြင်ဆင်မှု (မိတ်ကပ် + ဆံထုံး)",
    appointment_date: "2026-12-05",
    start_time: "08:30",
    status: "REQUESTED",
    total_amount_mmk: 450000,
    venue_type: "CLIENT_VENUE",
    venue_address: "နတ်မောက်လမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်",
    client_notes: "မနက်ပိုင်း မင်္ဂလာဦးဆွမ်းကျွေးပွဲအတွက် သဘာဝကျပြီး ရွှေရောင်ဆန်သော မိတ်ကပ်ပုံစံ လိုချင်ပါသည်။",
  },
  {
    id: "demo-book-002",
    client_name: "ဒေါ်နှင်းဝတ်ရည် (Daw Hnin Wutt Yee)",
    client_phone: "09798889900",
    artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    artist_name: "မေသူအောင် (May Thu Aung Bridal Glam)",
    service_id: "s1111111-1111-1111-1111-111111111113",
    service_title: "ပွဲတက် အလှမိတ်ကပ်နှင့် ဆံပင်ဒီဇိုင်း",
    appointment_date: "2026-12-10",
    start_time: "17:00",
    status: "ACCEPTED",
    total_amount_mmk: 180000,
    venue_type: "STUDIO",
    venue_address: "ဗဟန်း စတူဒီယို",
    client_notes: "နှစ်ပတ်လည် ကုမ္ပဏီဂုဏ်ပြုညစာစားပွဲအတွက် ဖြစ်ပါသည်။",
    artist_response: "ရက်ချိန်းလက်ခံပါသည်၊ ၁၅ မိနစ်စောရောက်ပေးပါရန်။",
  },
];

// 5. In-Memory Demonstrations for Artist Applications (Phase 2 Review Queue)
export const INITIAL_DEMO_APPLICATIONS: ArtistApplication[] = [
  {
    id: "app-001",
    artist_id: "artist-app-thiri",
    user_id: "u-applicant-001",
    status: "PENDING_REVIEW",
    full_name: "သီရိမေ (Thiri May)",
    phone_number: "09988776655",
    email: "thirimay@example.com",
    business_name: "Thiri May Glam & Glow",
    township_pcode: "MMR013014",
    township_name_my: "စမ်းချောင်း",
    experience_years: 4,
    bio_my: "စမ်းချောင်းမြို့နယ်တွင် စတူဒီယိုဖွင့်လှစ်ထားပြီး ခေတ်မီဆန်းသစ်သော မင်္ဂလာဆောင်နှင့် ပွဲတက်မိတ်ကပ်များကို အဓိကထား ဝန်ဆောင်မှုပေးပါသည်။",
    nrc_or_id_document_url: "https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=400&q=80",
    portfolio_sample_urls: "https://instagram.com/thirimay_glam",
    submitted_at: "2026-11-10T14:30:00Z",
  },
  {
    id: "app-002",
    artist_id: "artist-app-zin",
    user_id: "u-applicant-002",
    status: "NEEDS_MORE_INFORMATION",
    full_name: "ဇင်မင်းထွန်း (Zin Min Tun)",
    phone_number: "09771122334",
    email: "zinmintun@example.com",
    business_name: "Zin Min Bridal Artistry",
    township_pcode: "MMR004003",
    township_name_my: "မဟာအောင်မြေ",
    experience_years: 7,
    bio_my: "မန္တလေးမြို့ မဟာအောင်မြေတွင် သတို့သမီးနှင့် မော်ဒယ်မိတ်ကပ်များ ဖန်တီးပေးနေသော အနုပညာရှင်။",
    nrc_or_id_document_url: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80",
    portfolio_sample_urls: "https://facebook.com/zinminartistry",
    admin_reviewer_id: "u-admin-001",
    admin_decision_notes: "ကျေးဇူးပြု၍ NRC ကျောဘက်နှင့် စတူဒီယိုလိပ်စာ ဓာတ်ပုံ ထပ်မံဖြည့်စွက်ပေးပါရန်။",
    submitted_at: "2026-11-08T09:15:00Z",
    reviewed_at: "2026-11-09T11:20:00Z",
  },
];

// 6. In-Memory Demonstrations for Client Photo Consents (Privacy Engine)
export const INITIAL_DEMO_CONSENTS: PhotoConsent[] = [
  {
    id: "con-001",
    photo_id: "p-001",
    photo_url: "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=800&q=80",
    artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    artist_name: "မေသူအောင် (May Thu Aung Bridal Glam)",
    client_id: "u-client-001",
    client_name: "မစုမြတ်နိုး (Su Myat Noe)",
    booking_id: "demo-book-001",
    consent_status: "APPROVED",
    consent_version: "v1.0-2026",
    policy_reference: "Myanmar Beauty & Client Image Privacy Policy 2026",
    requested_at: "2026-11-01T10:05:00Z",
    responded_at: "2026-11-01T12:00:00Z",
  },
  {
    id: "con-002",
    photo_id: "p-005-priv",
    photo_url: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=80",
    artist_id: "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    artist_name: "မေသူအောင် (May Thu Aung Bridal Glam)",
    client_id: "u-client-001",
    client_name: "မစုမြတ်နိုး (Su Myat Noe)",
    booking_id: "demo-book-001",
    consent_status: "PENDING",
    consent_version: "v1.0-2026",
    policy_reference: "Myanmar Beauty & Client Image Privacy Policy 2026",
    requested_at: "2026-11-12T08:00:00Z",
  },
];

// 7. Initial Demonstrations for Platform Audit Logs
export const INITIAL_DEMO_AUDIT_LOGS: AuditLog[] = [
  {
    id: "log-001",
    actor_user_id: "u-admin-001",
    action: "APPLICATION_REQUEST_MORE_INFO",
    target_type: "artist_application",
    target_id: "app-002",
    details: "Requested NRC back side photo and studio physical address verification.",
    created_at: "2026-11-09T11:20:00Z",
  },
  {
    id: "log-002",
    actor_user_id: "u-client-001",
    action: "PHOTO_CONSENT_APPROVED",
    target_type: "portfolio_photo_consent",
    target_id: "con-001",
    details: "Client Su Myat Noe approved bridal morning glow photo publication.",
    created_at: "2026-11-01T12:00:00Z",
  },
];
