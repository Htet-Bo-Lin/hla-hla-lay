export type Locale = "my" | "en";

export interface TranslationDictionary {
  brandName: string;
  brandTagline: string;
  heroHeadline: string;
  heroSubheadline: string;
  heroBadge: string;
  exploreBtn: string;
  searchTitle: string;
  selectLocation: string;
  allLocations: string;
  selectCategory: string;
  allCategories: string;
  budgetLabel: string;
  searchBtn: string;
  resetFilterBtn: string;
  categoriesSectionTitle: string;
  categoriesSectionSubtitle: string;
  artistsSectionTitle: string;
  artistsSectionSubtitle: string;
  sampleDataNotice: string;
  sampleBadge: string;
  verifiedBadge: string;
  startingPrice: string;
  reviewsCount: string;
  experienceYears: string;
  travelBadge: string;
  requestBookingBtn: string;
  viewProfileBtn: string;
  navClient: string;
  navArtist: string;
  navAdmin: string;
  artistWorkspaceTitle: string;
  artistWorkspaceSubtitle: string;
  incomingBookingsTitle: string;
  acceptBtn: string;
  rejectBtn: string;
  manualPaymentTitle: string;
  recordPaymentBtn: string;
  aiAssistantTitle: string;
  aiAssistantDesc: string;
  adminTitle: string;
  adminSubtitle: string;
  adminVerifications: string;
  adminCategories: string;
  adminSystemStatus: string;
  bookingModalTitle: string;
  clientNameLabel: string;
  clientPhoneLabel: string;
  appointmentDateLabel: string;
  startTimeLabel: string;
  venueTypeLabel: string;
  venueStudio: string;
  venueClient: string;
  venueAddressLabel: string;
  notesLabel: string;
  submitRequestBtn: string;
  cancelBtn: string;
  bookingSuccessTitle: string;
  bookingSuccessDesc: string;
  statusRequested: string;
  statusAccepted: string;
  statusRejected: string;
  statusConfirmed: string;
  footerRights: string;
  footerLocation: string;

  // Phase 2 Additions
  photoPrivacyTitle: string;
  photoPrivacyDesc: string;
  consentPending: string;
  consentApproved: string;
  consentRejected: string;
  consentRevoked: string;
  approveConsentBtn: string;
  rejectConsentBtn: string;
  revokeConsentBtn: string;
  consentRevokeWarning: string;
  socialLinksTitle: string;
  addSocialBtn: string;
  unverifiedBadge: string;
  verifiedSocialBadge: string;
  portfolioTitle: string;
  uploadPhotoBtn: string;
  isClientPhotoLabel: string;
  clientConsentNotice: string;
  privateStatus: string;
  publicStatus: string;
  adminAppReviewTitle: string;
  adminAppStatusFilter: string;
  approveAppBtn: string;
  rejectAppBtn: string;
  requestInfoBtn: string;
  auditLogsTitle: string;
  actionColumn: string;
  actorColumn: string;
  targetColumn: string;
  timeColumn: string;
}

export const translations: Record<Locale, TranslationDictionary> = {
  my: {
    brandName: "လှလှလေး (Hla Hla Lay)",
    brandTagline: "မြန်မာ့ထိပ်တန်း မိတ်ကပ်ပညာရှင်များနှင့် ချိတ်ဆက်ရာ",
    heroHeadline: "သင့်ရဲ့ အလှပဆုံးနေ့ရက်များအတွက် အကောင်းဆုံး မိတ်ကပ်ပညာရှင်များကို ရှာဖွေပါ",
    heroSubheadline: "မင်္ဂလာသတို့သမီး၊ မြန်မာ့ရိုးရာ မင်္ဂလာဆောင်၊ ညစာစားပွဲနှင့် အခမ်းအနားများအတွက် စိတ်ကြိုက်မိတ်ကပ်ပညာရှင်များကို တစ်နေရာတည်းတွင် ကြည့်ရှုပြီး ရက်ချိန်းတောင်းဆိုနိုင်ပါပြီ။",
    heroBadge: "မြန်မာနိုင်ငံ၏ ပထမဆုံး စိတ်ချရသော မိတ်ကပ်ပလက်ဖောင်း",
    exploreBtn: "မိတ်ကပ်ပညာရှင်များ ကြည့်မည်",
    searchTitle: "မိတ်ကပ်ပညာရှင်နှင့် ဝန်ဆောင်မှု ရှာဖွေရန်",
    selectLocation: "မြို့နယ် ရွေးချယ်ပါ",
    allLocations: "မြို့နယ်အားလုံး (မြန်မာတစ်နိုင်ငံလုံး)",
    selectCategory: "မိတ်ကပ်အမျိုးအစား ရွေးချယ်ပါ",
    allCategories: "အမျိုးအစားအားလုံး",
    budgetLabel: "အများဆုံး ကျသင့်ငွေ (ကျပ်)",
    searchBtn: "ရှာဖွေမည်",
    resetFilterBtn: "မူလအတိုင်း ပြန်ထားမည်",
    categoriesSectionTitle: "မိတ်ကပ် ဝန်ဆောင်မှု အမျိုးအစားများ",
    categoriesSectionSubtitle: "သင့်အခမ်းအနားနှင့် လိုက်ဖက်သော အထူးပြု မိတ်ကပ်လက်ရာများကို ရွေးချယ်ပါ",
    artistsSectionTitle: "လူကြိုက်များသော မိတ်ကပ်ပညာရှင်များ",
    artistsSectionSubtitle: "အဆင့်သတ်မှတ်ချက်မြင့်မားပြီး အတွေ့အကြုံရင့်ကျက်သော ပညာရှင်များ",
    sampleDataNotice: "သတိပြုရန် - ဤပရိုဖိုင်များသည် စနစ်စမ်းသပ်ရန် နမူနာသရုပ်ပြအချက်အလက် (Demonstration Sample) သာ ဖြစ်ပါသည်။",
    sampleBadge: "နမူနာ သရုပ်ပြ ပရိုဖိုင်",
    verifiedBadge: "စိစစ်အတည်ပြုပြီး",
    startingPrice: "အခြေခံဈေးနှုန်း",
    reviewsCount: "သုံးသပ်ချက်",
    experienceYears: "နှစ် အတွေ့အကြုံ",
    travelBadge: "အိမ်တိုင်ရာရောက် ဝန်ဆောင်မှုပေးသည်",
    requestBookingBtn: "ရက်ချိန်း တောင်းဆိုမည်",
    viewProfileBtn: "ပရိုဖိုင်နှင့် လက်ရာများ ကြည့်မည်",
    navClient: "ဖောက်သည် ရှာဖွေရေး (Client)",
    navArtist: "မိတ်ကပ်ပညာရှင် နေရာ (Artist)",
    navAdmin: "စီမံခန့်ခွဲသူ နေရာ (Admin)",
    artistWorkspaceTitle: "မိတ်ကပ်ပညာရှင် သီးသန့် လုပ်ငန်းခွင်",
    artistWorkspaceSubtitle: "သင့်လုပ်ငန်း ပရိုဖိုင်၊ လက်ခံရရှိသော ရက်ချိန်းများ၊ လက်ရာဓာတ်ပုံများနှင့် ငွေစာရင်းများကို စီမံပါ",
    incomingBookingsTitle: "လက်ခံရရှိသော ရက်ချိန်းတောင်းဆိုမှုများ",
    acceptBtn: "လက်ခံမည်",
    rejectBtn: "ငြင်းပယ်မည်",
    manualPaymentTitle: "ငွေပေးချေမှု အခြေအနေ မှတ်တမ်းတင်ခြင်း (အစမ်းအဆင့်)",
    recordPaymentBtn: "ငွေလက်ခံရရှိမှု မှတ်တမ်းတင်မည်",
    aiAssistantTitle: "မိတ်ကပ်လုပ်ငန်း စီမံခန့်ခွဲမှု AI လက်ထောက် (မကြာမီ လာမည်)",
    aiAssistantDesc: "မြန်မာဘာသာနှင့် အင်္ဂလိပ်ဘာသာ နှစ်မျိုးလုံးဖြင့် ဖောက်သည်မေးမြန်းမှုများကို အလိုအလျောက် ဖြေကြားပေးပြီး ရက်ချိန်းစီမံပေးနိုင်မည့် AI လက်ထောက်။",
    adminTitle: "ပလက်ဖောင်း စီမံခန့်ခွဲရေး ဗဟို (Platform Admin)",
    adminSubtitle: "မိတ်ကပ်ပညာရှင် လျှောက်ထားလွှာ စိစစ်အတည်ပြုခြင်း၊ လျှို့ဝှက်ချက် စောင့်ကြည့်ခြင်းနှင့် စနစ်လည်ပတ်မှု",
    adminVerifications: "ပညာရှင် အတည်ပြုရေး",
    adminCategories: "ဝန်ဆောင်မှု အမျိုးအစားများ",
    adminSystemStatus: "စနစ် အခြေအနေ",
    bookingModalTitle: "မိတ်ကပ် ရက်ချိန်း တောင်းဆိုခြင်း",
    clientNameLabel: "သင့်အမည်",
    clientPhoneLabel: "ဖုန်းနံပါတ် (ဆက်သွယ်ရန်)",
    appointmentDateLabel: "ရက်ချိန်းရက်စွဲ",
    startTimeLabel: "စတင်လိုသည့် အချိန်",
    venueTypeLabel: "အလှပြင်ဆင်မည့် နေရာ",
    venueStudio: "ပညာရှင်၏ စတူဒီယိုတွင်",
    venueClient: "မိမိနေရာ (အိမ်/ဟိုတယ်)",
    venueAddressLabel: "လိပ်စာ အပြည့်အစုံ",
    notesLabel: "အထူးမှာကြားချက် သို့မဟုတ် မိတ်ကပ်ပုံစံ",
    submitRequestBtn: "ရက်ချိန်း တောင်းဆိုမှု ပေးပို့မည်",
    cancelBtn: "ပယ်ဖျက်မည်",
    bookingSuccessTitle: "ရက်ချိန်းတောင်းဆိုမှု အောင်မြင်ပါသည်!",
    bookingSuccessDesc: "မိတ်ကပ်ပညာရှင်ထံသို့ သင်၏ ရက်ချိန်းတောင်းဆိုမှု ပေးပို့ပြီးပါပြီ။ ပညာရှင်မှ အတည်ပြုသည့်အခါ ဖုန်းဖြင့် အကြောင်းကြားပေးပါမည်။",
    statusRequested: "တောင်းဆိုထားဆဲ",
    statusAccepted: "လက်ခံထားသည်",
    statusRejected: "ငြင်းပယ်ထားသည်",
    statusConfirmed: "အတည်ပြုပြီး",
    footerRights: "မူပိုင်ခွင့် © ၂၀၂၆ လှလှလေး (Hla Hla Lay)။ မူပိုင်ခွင့်များ ရယူထားပြီး။",
    footerLocation: "ရန်ကုန်၊ မြန်မာနိုင်ငံ",

    // Phase 2
    photoPrivacyTitle: "ဖောက်သည် ဓာတ်ပုံ လျှို့ဝှက်ချက်နှင့် သဘောတူညီချက်များ",
    photoPrivacyDesc: "မိတ်ကပ်ပညာရှင်များတင်ပြထားသော သင့်ဓာတ်ပုံများကို စစ်ဆေးပြီး လူသိရှင်ကြား ဖော်ပြခွင့် ပေးနိုင်ပါသည် (သို့မဟုတ်) ခွင့်ပြုချက် ပြန်လည်ရုပ်သိမ်းနိုင်ပါသည်။",
    consentPending: "ခွင့်ပြုချက် စောင့်ဆိုင်းဆဲ",
    consentApproved: "ခွင့်ပြုထားသည် (Public)",
    consentRejected: "ငြင်းပယ်ထားသည်",
    consentRevoked: "ခွင့်ပြုချက် ရုပ်သိမ်းထားသည် (Hidden)",
    approveConsentBtn: "ဖော်ပြခွင့် ပြုမည်",
    rejectConsentBtn: "ငြင်းပယ်မည်",
    revokeConsentBtn: "ခွင့်ပြုချက် ပြန်လည်ရုပ်သိမ်းမည်",
    consentRevokeWarning: "ခွင့်ပြုချက် ရုပ်သိမ်းလိုက်ပါက အဆိုပါဓာတ်ပုံကို အများပြည်သူကြည့်ရှုနိုင်သော နေရာအားလုံးမှ ချက်ချင်း ဖယ်ရှားပေးမည် ဖြစ်ပါသည်။",
    socialLinksTitle: "လူမှုကွန်ရက် လင့်ခ်များ",
    addSocialBtn: "လင့်ခ် အသစ်ထည့်မည်",
    unverifiedBadge: "မစစ်ဆေးရသေးပါ (Unverified)",
    verifiedSocialBadge: "စစ်ဆေးပြီး (Verified)",
    portfolioTitle: "လက်ရာ မိတ်ကပ်ဓာတ်ပုံများ (Portfolio)",
    uploadPhotoBtn: "ဓာတ်ပုံ အသစ်တင်မည်",
    isClientPhotoLabel: "ဖောက်သည်၏ ဓာတ်ပုံဖြစ်ပါသည် (Client Photo)",
    clientConsentNotice: "ဖောက်သည်ဓာတ်ပုံဖြစ်ပါက သက်ဆိုင်ရာဖောက်သည်၏ သဘောတူခွင့်ပြုချက် မရမချင်း အများပြည်သူသို့ လုံးဝပြသမည် မဟုတ်ပါ။",
    privateStatus: "သီးသန့် (Private)",
    publicStatus: "အများပြည်သူ (Public)",
    adminAppReviewTitle: "မိတ်ကပ်ပညာရှင် လျှောက်ထားလွှာများ စိစစ်ခြင်း",
    adminAppStatusFilter: "အခြေအနေ စစ်ထုတ်ရန်",
    approveAppBtn: "လျှောက်လွှာ အတည်ပြုမည်",
    rejectAppBtn: "ငြင်းပယ်မည်",
    requestInfoBtn: "အချက်အလက် ထပ်တောင်းမည်",
    auditLogsTitle: "စနစ် စစ်ဆေးမှု မှတ်တမ်းများ (Audit Logs)",
    actionColumn: "လုပ်ဆောင်ချက်",
    actorColumn: "လုပ်ဆောင်သူ",
    targetColumn: "ပစ်မှတ်",
    timeColumn: "အချိန်",
  },
  en: {
    brandName: "Hla Hla Lay (လှလှလေး)",
    brandTagline: "Connecting Myanmar's Premier Makeup Artists",
    heroHeadline: "Discover the Finest Makeup Artists for Your Most Special Days",
    heroSubheadline: "Find, review portfolios, and request bookings with verified professional makeup artists across Myanmar for weddings, galas, and photoshoots.",
    heroBadge: "Myanmar's Trusted Beauty Marketplace",
    exploreBtn: "Explore Artists",
    searchTitle: "Search Artists & Beauty Services",
    selectLocation: "Select Township",
    allLocations: "All Townships (Nationwide Myanmar)",
    selectCategory: "Select Service Category",
    allCategories: "All Categories",
    budgetLabel: "Max Budget (MMK)",
    searchBtn: "Search",
    resetFilterBtn: "Reset Filters",
    categoriesSectionTitle: "Makeup Artistry Categories",
    categoriesSectionSubtitle: "Select specialized beauty services tailored for your celebration",
    artistsSectionTitle: "Featured Makeup Artists",
    artistsSectionSubtitle: "Highly reviewed and experienced professionals",
    sampleDataNotice: "Notice: These profiles are demonstration samples for prototype evaluation only.",
    sampleBadge: "Demonstration Sample",
    verifiedBadge: "Verified Artist",
    startingPrice: "Starting from",
    reviewsCount: "reviews",
    experienceYears: "yrs exp",
    travelBadge: "Travels to Client",
    requestBookingBtn: "Request Booking",
    viewProfileBtn: "View Profile & Portfolio",
    navClient: "Client Discovery",
    navArtist: "Artist Workspace",
    navAdmin: "Platform Admin",
    artistWorkspaceTitle: "Artist Business Workspace",
    artistWorkspaceSubtitle: "Manage your business profile, incoming requests, portfolios, and financial records",
    incomingBookingsTitle: "Incoming Booking Requests",
    acceptBtn: "Accept",
    rejectBtn: "Reject",
    manualPaymentTitle: "Manual Payment Tracking (Phase 1 Ready)",
    recordPaymentBtn: "Record Payment Received",
    aiAssistantTitle: "AI Business Assistant (Coming Soon)",
    aiAssistantDesc: "Bilingual AI assistant supporting Burmese and English to handle client inquiries and scheduling automatically.",
    adminTitle: "Platform Administration",
    adminSubtitle: "Artist verification, client privacy compliance, and marketplace operations",
    adminVerifications: "Artist Verification",
    adminCategories: "Categories",
    adminSystemStatus: "System Status",
    bookingModalTitle: "Request Makeup Appointment",
    clientNameLabel: "Your Name",
    clientPhoneLabel: "Phone Number (Contact)",
    appointmentDateLabel: "Appointment Date",
    startTimeLabel: "Preferred Start Time",
    venueTypeLabel: "Service Location",
    venueStudio: "Artist's Studio",
    venueClient: "Client Venue (Home / Hotel)",
    venueAddressLabel: "Complete Address",
    notesLabel: "Special Notes / Style Preferences",
    submitRequestBtn: "Submit Booking Request",
    cancelBtn: "Cancel",
    bookingSuccessTitle: "Booking Request Submitted!",
    bookingSuccessDesc: "Your request has been delivered to the artist. You will be notified via phone once confirmed.",
    statusRequested: "Pending Review",
    statusAccepted: "Accepted",
    statusRejected: "Declined",
    statusConfirmed: "Confirmed",
    footerRights: "Copyright © 2026 Hla Hla Lay. All rights reserved.",
    footerLocation: "Yangon, Myanmar",

    // Phase 2
    photoPrivacyTitle: "Client Photo Privacy & Consent Requests",
    photoPrivacyDesc: "Review and control client photo publication requests submitted by makeup artists, with instantaneous revocation rights.",
    consentPending: "Pending Consent",
    consentApproved: "Approved (Public)",
    consentRejected: "Declined",
    consentRevoked: "Revoked (Hidden)",
    approveConsentBtn: "Approve Publication",
    rejectConsentBtn: "Decline",
    revokeConsentBtn: "Revoke Consent",
    consentRevokeWarning: "Revoking consent will immediately remove this photograph from all public listings and galleries.",
    socialLinksTitle: "Social Media Links",
    addSocialBtn: "Add Social Link",
    unverifiedBadge: "Unverified",
    verifiedSocialBadge: "Verified",
    portfolioTitle: "Portfolio Galleries",
    uploadPhotoBtn: "Upload Photo",
    isClientPhotoLabel: "This is a client photograph (Requires Consent)",
    clientConsentNotice: "Client photographs remain strictly private until explicit client consent is approved.",
    privateStatus: "Private",
    publicStatus: "Public",
    adminAppReviewTitle: "Artist Application Review Queue",
    adminAppStatusFilter: "Filter by Status",
    approveAppBtn: "Approve Artist",
    rejectAppBtn: "Reject",
    requestInfoBtn: "Request More Info",
    auditLogsTitle: "System Audit Logs",
    actionColumn: "Action",
    actorColumn: "Actor",
    targetColumn: "Target",
    timeColumn: "Timestamp",
  },
};
