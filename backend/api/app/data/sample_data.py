"""
Verifiable Seed Data & Clearly Labeled Demonstration Sample Profiles
Conforms strictly to MIMU Myanmar administrative standards and Phase 1 sample rules.
"""
from decimal import Decimal
from typing import List, Dict, Any

# 1. Official Myanmar Administrative Locations (MIMU Standard)
OFFICIAL_MYANMAR_LOCATIONS: List[Dict[str, Any]] = [
    {
        "pcode": "MMR013006",
        "name_my": "ဗဟန်း",
        "name_en": "Bahan",
        "region_pcode": "MMR013",
        "region_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "region_en": "Yangon Region",
        "latitude": 16.8152,
        "longitude": 96.1558
    },
    {
        "pcode": "MMR013007",
        "name_my": "ဒဂုံ",
        "name_en": "Dagon",
        "region_pcode": "MMR013",
        "region_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "region_en": "Yangon Region",
        "latitude": 16.7972,
        "longitude": 96.1465
    },
    {
        "pcode": "MMR013009",
        "name_my": "ကမာရွတ်",
        "name_en": "Kamayut",
        "region_pcode": "MMR013",
        "region_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "region_en": "Yangon Region",
        "latitude": 16.8286,
        "longitude": 96.1294
    },
    {
        "pcode": "MMR013014",
        "name_my": "စမ်းချောင်း",
        "name_en": "Sanchaung",
        "region_pcode": "MMR013",
        "region_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "region_en": "Yangon Region",
        "latitude": 16.8042,
        "longitude": 96.1328
    },
    {
        "pcode": "MMR013025",
        "name_my": "ရန်ကင်း",
        "name_en": "Yankin",
        "region_pcode": "MMR013",
        "region_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "region_en": "Yangon Region",
        "latitude": 16.8361,
        "longitude": 96.1667
    },
    {
        "pcode": "MMR004001",
        "name_my": "ချမ်းအေးသာစံ",
        "name_en": "Chanayethazan",
        "region_pcode": "MMR004",
        "region_my": "မန္တလေးတိုင်းဒေသကြီး",
        "region_en": "Mandalay Region",
        "latitude": 21.9750,
        "longitude": 96.0833
    },
    {
        "pcode": "MMR004002",
        "name_my": "မဟာအောင်မြေ",
        "name_en": "Mahaaungmye",
        "region_pcode": "MMR004",
        "region_my": "မန္တလေးတိုင်းဒေသကြီး",
        "region_en": "Mandalay Region",
        "latitude": 21.9542,
        "longitude": 96.0825
    },
    {
        "pcode": "MMR018001",
        "name_my": "ဇမ္ဗူသီရိ",
        "name_en": "Zabuthiri",
        "region_pcode": "MMR018",
        "region_my": "နေပြည်တော် ပြည်ထောင်စုနယ်မြေ",
        "region_en": "Naypyidaw Union Territory",
        "latitude": 19.7450,
        "longitude": 96.1297
    },
    {
        "pcode": "MMR014001",
        "name_my": "တောင်ကြီး",
        "name_en": "Taunggyi",
        "region_pcode": "MMR014",
        "region_my": "ရှမ်းပြည်နယ်",
        "region_en": "Shan State",
        "latitude": 20.7833,
        "longitude": 97.0333
    }
]

# 2. Canonical Makeup Categories
CANONICAL_SERVICE_CATEGORIES: List[Dict[str, Any]] = [
    {
        "id": "bridal",
        "name_my": "သတို့သမီး မိတ်ကပ်",
        "name_en": "Bridal Makeup",
        "description_my": "မင်္ဂလာအခမ်းအနားကြီးများအတွက် အကောင်းမွန်ဆုံး သတို့သမီး အလှပြင်ဆင်မှု",
        "description_en": "Luxury bridal hair and makeup artistry for wedding ceremonies",
        "icon_name": "heart",
        "sort_order": 1
    },
    {
        "id": "traditional_wedding",
        "name_my": "ရိုးရာ မင်္ဂလာဆောင်",
        "name_en": "Traditional Myanmar Wedding",
        "description_my": "မြန်မာ့ရိုးရာ မင်္ဂလာဝတ်စုံနှင့် အထူးလိုက်ဖက်ညီသော မိတ်ကပ်နှင့် ဆံထုံးဒီဇိုင်း",
        "description_en": "Authentic Myanmar traditional wedding makeup and classic floral hair arrangement",
        "icon_name": "crown",
        "sort_order": 2
    },
    {
        "id": "event_party",
        "name_my": "ပွဲတက် မိတ်ကပ်",
        "name_en": "Event & Evening Glam",
        "description_my": "ညစာစားပွဲ၊ မွေးနေ့ပွဲနှင့် အခမ်းအနားပွဲများအတွက် ထင်ပေါ်လှပသော မိတ်ကပ်",
        "description_en": "Sophisticated evening glam for galas, dinners, and special occasions",
        "icon_name": "sparkles",
        "sort_order": 3
    },
    {
        "id": "photoshoot",
        "name_my": "ဓာတ်ပုံရိုက် / ဖက်ရှင်",
        "name_en": "Photoshoot & Editorial",
        "description_my": "ကင်မရာနှင့် အလင်းအမှောင်တွင် အပြစ်အနာအဆာကင်းစင်သော စတူဒီယို မိတ်ကပ်",
        "description_en": "High-definition flawless finish optimized for professional camera lenses",
        "icon_name": "camera",
        "sort_order": 4
    },
    {
        "id": "daily_glam",
        "name_my": "နေ့စဉ်လှပ သဘာဝမိတ်ကပ်",
        "name_en": "Natural & Daily Glow",
        "description_my": "ပေါ့ပါးလန်းဆန်းပြီး သဘာဝအတိုင်းလှပစေသော အလှမိတ်ကပ်",
        "description_en": "Lightweight, radiant natural glow for day engagements and casual events",
        "icon_name": "sun",
        "sort_order": 5
    },
    {
        "id": "masterclass",
        "name_my": "မိတ်ကပ်သင်တန်း",
        "name_en": "Masterclass & Training",
        "description_my": "မိတ်ကပ်အခြေခံမှ ပရော်ဖက်ရှင်နယ်အဆင့်အထိ သီးသန့်လေ့ကျင့်သင်ကြားပေးခြင်း",
        "description_en": "One-on-one professional beauty mentorship and technique masterclasses",
        "icon_name": "book-open",
        "sort_order": 6
    }
]

# 3. Explicit Demonstration Sample Artists (Clearly Labeled Sample Data)
DEMONSTRATION_SAMPLE_ARTISTS: List[Dict[str, Any]] = [
    {
        "id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        "business_name": "မေသူအောင် (May Thu Aung Bridal Glam)",
        "slug": "may-thu-aung-bridal",
        "bio_my": "သတို့သမီး မိတ်ကပ်နှင့် ရိုးရာမင်္ဂလာဝတ်စုံ အလှပြင်ဆင်မှုတွင် (၈) နှစ်ကျော် အတွေ့အကြုံရှိပြီး သဘာဝကျကျ ထင်ပေါ်လှပစေသော လက်ရာများ ဖန်တီးပေးပါသည်။ [နမူနာ သရုပ်ပြ ပရိုဖိုင် / Demonstration Sample Only]",
        "bio_en": "Over 8 years experience specializing in modern bridal and traditional Myanmar wedding elegance. [Demonstration Sample Profile]",
        "experience_years": 8,
        "township_pcode": "MMR013006",
        "township_name_my": "ဗဟန်း",
        "region_name_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "studio_address": "အမှတ် (၄၅)၊ ဆရာစံလမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်",
        "travels_to_client": True,
        "is_verified": False,
        "is_sample": True,
        "sample_notice_my": "ဤအချက်အလက်များသည် စမ်းသပ်သရုပ်ပြရန်အတွက်သာ ဖြစ်ပါသည် (Sample Data)",
        "rating_average": 4.95,
        "total_reviews": 42,
        "starting_price_mmk": 250000,
        "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=400&q=80",
        "services": [
            {
                "id": "s1111111-1111-1111-1111-111111111111",
                "category_id": "bridal",
                "title_my": "သတို့သမီး အထူးအလှပြင်ဆင်မှု (မိတ်ကပ် + ဆံထုံး)",
                "title_en": "Signature Bridal Package (Hair & Makeup)",
                "price_mmk": 450000,
                "duration_minutes": 180,
                "includes_hair": True
            },
            {
                "id": "s1111111-1111-1111-1111-111111111112",
                "category_id": "traditional_wedding",
                "title_my": "မြန်မာ့ရိုးရာ မင်္ဂလာဆောင် သီးသန့်အလှဆင်ခြင်း",
                "title_en": "Authentic Myanmar Traditional Wedding Package",
                "price_mmk": 380000,
                "duration_minutes": 150,
                "includes_hair": True
            },
            {
                "id": "s1111111-1111-1111-1111-111111111113",
                "category_id": "event_party",
                "title_my": "ပွဲတက် အလှမိတ်ကပ်နှင့် ဆံပင်ဒီဇိုင်း",
                "title_en": "Evening Glam & Gala Hair",
                "price_mmk": 180000,
                "duration_minutes": 90,
                "includes_hair": True
            }
        ],
        "portfolio": [
            {
                "media_url": "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=800&q=80",
                "caption_my": "သတို့သမီး မင်္ဂလာဦးနံနက်ခင်း ရွှေရောင်လွှမ်းအလှ [Sample]",
                "is_featured": True
            },
            {
                "media_url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80",
                "caption_my": "မြန်မာ့ရိုးရာ ပန်းချီဆန်သော ဆံထုံးအလှ [Sample]",
                "is_featured": False
            }
        ]
    },
    {
        "id": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
        "business_name": "ဖြိုးဝေယံ (Phyo Wai Yan Beauty Studio)",
        "slug": "phyo-wai-yan-studio",
        "bio_my": "ဖက်ရှင်ဓာတ်ပုံရိုက်၊ မော်ဒယ်ရှိုးနှင့် ညနေခင်းပွဲတက် အဆင့်မြင့်မိတ်ကပ်များတွင် ကျွမ်းကျင်သော မိတ်ကပ်ဖန်တီးရှင်။ [နမူနာ သရုပ်ပြ ပရိုဖိုင် / Demonstration Sample Only]",
        "bio_en": "Celebrity stylist and high-fashion editorial makeup artist in Kamayut. [Demonstration Sample Profile]",
        "experience_years": 6,
        "township_pcode": "MMR013009",
        "township_name_my": "ကမာရွတ်",
        "region_name_my": "ရန်ကုန်တိုင်းဒေသကြီး",
        "studio_address": "လှည်းတန်းလမ်းမကြီး၊ ကမာရွတ်မြို့နယ်၊ ရန်ကုန်",
        "travels_to_client": True,
        "is_verified": False,
        "is_sample": True,
        "sample_notice_my": "ဤအချက်အလက်များသည် စမ်းသပ်သရုပ်ပြရန်အတွက်သာ ဖြစ်ပါသည် (Sample Data)",
        "rating_average": 4.88,
        "total_reviews": 36,
        "starting_price_mmk": 150000,
        "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=400&q=80",
        "services": [
            {
                "id": "s2222222-2222-2222-2222-222222222221",
                "category_id": "photoshoot",
                "title_my": "ဖက်ရှင် / စတူဒီယို ဓာတ်ပုံရိုက် မိတ်ကပ်",
                "title_en": "High-Definition Editorial Photoshoot Makeup",
                "price_mmk": 220000,
                "duration_minutes": 100,
                "includes_hair": True
            },
            {
                "id": "s2222222-2222-2222-2222-222222222222",
                "category_id": "event_party",
                "title_my": "ညစာစားပွဲနှင့် ပါတီပွဲတက် မိတ်ကပ်",
                "title_en": "Gala Party & Red Carpet Look",
                "price_mmk": 150000,
                "duration_minutes": 75,
                "includes_hair": True
            }
        ],
        "portfolio": [
            {
                "media_url": "https://images.unsplash.com/photo-1512496015851-a90fb38ba796?auto=format&fit=crop&w=800&q=80",
                "caption_my": "ခေတ်မီ အလင်းအမှောင် ကင်မရာမိတ်ကပ် [Sample]",
                "is_featured": True
            }
        ]
    },
    {
        "id": "c3d4e5f6-a7b8-9c0d-1e2f-3a4b5c6d7e8f",
        "business_name": "နန်းခင်ဇေယျာ (Nang Khin Zayar - Mandalay Heritage)",
        "slug": "nang-khin-zayar-mandalay",
        "bio_my": "မန္တလေးမြို့တော်၏ ယဉ်ကျေးမှုအမွေအနှစ်နှင့် လိုက်ဖက်သော ရှေးရိုးရာ မင်္ဂလာမိတ်ကပ်နှင့် ခေတ်ပေါ်မိတ်ကပ် ပေါင်းစပ်ဖန်တီးမှု။ [နမူနာ သရုပ်ပြ ပရိုဖိုင် / Demonstration Sample Only]",
        "bio_en": "Mandalay-based traditional royal court wedding styling and modern bridal glow. [Demonstration Sample Profile]",
        "experience_years": 10,
        "township_pcode": "MMR004001",
        "township_name_my": "ချမ်းအေးသာစံ",
        "region_name_my": "မန္တလေးတိုင်းဒေသကြီး",
        "studio_address": "၇၃ လမ်း၊ ချမ်းအေးသာစံမြို့နယ်၊ မန္တလေး",
        "travels_to_client": True,
        "is_verified": False,
        "is_sample": True,
        "sample_notice_my": "ဤအချက်အလက်များသည် စမ်းသပ်သရုပ်ပြရန်အတွက်သာ ဖြစ်ပါသည် (Sample Data)",
        "rating_average": 4.98,
        "total_reviews": 64,
        "starting_price_mmk": 200000,
        "avatar_url": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=400&q=80",
        "services": [
            {
                "id": "s3333333-3333-3333-3333-333333333331",
                "category_id": "traditional_wedding",
                "title_my": "မန္တလေးရိုးရာ နန်းတွင်းမင်္ဂလာဝတ်စုံ အလှပြင်ဆင်မှု",
                "title_en": "Mandalay Royal Court Heritage Bridal Styling",
                "price_mmk": 500000,
                "duration_minutes": 200,
                "includes_hair": True
            },
            {
                "id": "s3333333-3333-3333-3333-333333333332",
                "category_id": "bridal",
                "title_my": "ခေတ်ပေါ် သတို့သမီး ညနေခင်း အလှ",
                "title_en": "Contemporary Evening Reception Bridal Look",
                "price_mmk": 350000,
                "duration_minutes": 120,
                "includes_hair": True
            }
        ],
        "portfolio": [
            {
                "media_url": "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=800&q=80",
                "caption_my": "နန်းတွင်းမြန်မာ့ရိုးရာ သတို့သမီး အလှ [Sample]",
                "is_featured": True
            }
        ]
    }
]
