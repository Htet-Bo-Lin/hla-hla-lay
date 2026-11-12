"use client";

import React, { useState, useMemo } from "react";
import {
  Sparkles,
  MapPin,
  Calendar,
  Clock,
  Star,
  CheckCircle2,
  AlertTriangle,
  Search,
  Filter,
  DollarSign,
  Heart,
  Crown,
  Camera,
  Sun,
  BookOpen,
  Briefcase,
  UserCheck,
  ShieldCheck,
  ChevronRight,
  X,
  Phone,
  User,
  ArrowRight,
  Bot,
  Building2,
  Check,
  Ban
} from "lucide-react";

import {
  MYANMAR_LOCATIONS,
  SERVICE_CATEGORIES,
  SAMPLE_ARTISTS,
  INITIAL_DEMO_BOOKINGS,
  ArtistProfile,
  BookingItem,
} from "@/lib/sample-data";
import { translations, Locale } from "@/lib/i18n/translations";

export default function HomePage() {
  const [locale, setLocale] = useState<Locale>("my");
  const [currentRoleView, setCurrentRoleView] = useState<"client" | "artist" | "admin">("client");
  
  // Search and Filter State
  const [selectedTownship, setSelectedTownship] = useState<string>("");
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [maxBudget, setMaxBudget] = useState<number>(600000);
  const [searchKeyword, setSearchKeyword] = useState<string>("");

  // Booking Modal State
  const [selectedArtistForBooking, setSelectedArtistForBooking] = useState<ArtistProfile | null>(null);
  const [selectedServiceId, setSelectedServiceId] = useState<string>("");
  const [clientName, setClientName] = useState<string>("");
  const [clientPhone, setClientPhone] = useState<string>("");
  const [appointmentDate, setAppointmentDate] = useState<string>("2026-12-15");
  const [appointmentTime, setAppointmentTime] = useState<string>("09:00");
  const [venueType, setVenueType] = useState<"STUDIO" | "CLIENT_VENUE">("CLIENT_VENUE");
  const [venueAddress, setVenueAddress] = useState<string>("");
  const [clientNotes, setClientNotes] = useState<string>("");
  const [bookingSubmittedSuccess, setBookingSubmittedSuccess] = useState<boolean>(false);
  const [lastSubmittedBooking, setLastSubmittedBooking] = useState<BookingItem | null>(null);

  // Artist Workspace State (Demonstration bookings)
  const [artistBookings, setArtistBookings] = useState<BookingItem[]>(INITIAL_DEMO_BOOKINGS);
  const [recordedPayments, setRecordedPayments] = useState<
    Array<{ bookingId: string; amount: number; method: string; date: string }>
  >([]);

  const t = translations[locale];

  // Filtered Artists Memo
  const filteredArtists = useMemo(() => {
    return SAMPLE_ARTISTS.filter((artist) => {
      if (selectedTownship && artist.township_pcode !== selectedTownship) {
        return false;
      }
      if (selectedCategory) {
        const hasCategory = artist.services.some((s) => s.category_id === selectedCategory);
        if (!hasCategory) return false;
      }
      if (artist.starting_price_mmk > maxBudget) {
        return false;
      }
      if (searchKeyword.trim()) {
        const query = searchKeyword.toLowerCase();
        const matchesName = artist.business_name.toLowerCase().includes(query);
        const matchesBio = artist.bio_my.toLowerCase().includes(query) || artist.bio_en.toLowerCase().includes(query);
        const matchesLocation = artist.township_name_my.toLowerCase().includes(query);
        if (!matchesName && !matchesBio && !matchesLocation) return false;
      }
      return true;
    });
  }, [selectedTownship, selectedCategory, maxBudget, searchKeyword]);

  // Handle Booking Request Submission
  const handleOpenBookingModal = (artist: ArtistProfile) => {
    setSelectedArtistForBooking(artist);
    setSelectedServiceId(artist.services[0]?.id || "");
    setBookingSubmittedSuccess(false);
  };

  const handleBookingSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedArtistForBooking) return;

    const chosenService = selectedArtistForBooking.services.find((s) => s.id === selectedServiceId) || selectedArtistForBooking.services[0];
    const newBooking: BookingItem = {
      id: `req-${Date.now().toString().slice(-6)}`,
      client_name: clientName || (locale === "my" ? "မစုမြတ်နိုး" : "Su Myat Noe"),
      client_phone: clientPhone || "09450011223",
      artist_id: selectedArtistForBooking.id,
      artist_name: selectedArtistForBooking.business_name,
      service_id: chosenService.id,
      service_title: chosenService.title_my,
      appointment_date: appointmentDate,
      start_time: appointmentTime,
      status: "REQUESTED",
      total_amount_mmk: chosenService.price_mmk,
      venue_type: venueType,
      venue_address: venueAddress || (venueType === "STUDIO" ? selectedArtistForBooking.studio_address : "ရန်ကုန်မြို့နယ်အတွင်း"),
      client_notes: clientNotes,
    };

    setArtistBookings((prev) => [newBooking, ...prev]);
    setLastSubmittedBooking(newBooking);
    setBookingSubmittedSuccess(true);
  };

  // Artist Actions on Booking Requests
  const handleArtistAction = (bookingId: string, action: "ACCEPT" | "REJECT") => {
    setArtistBookings((prev) =>
      prev.map((b) => {
        if (b.id === bookingId) {
          return {
            ...b,
            status: action === "ACCEPT" ? "ACCEPTED" : "REJECTED",
            artist_response:
              action === "ACCEPT"
                ? locale === "my"
                  ? "ရက်ချိန်းလက်ခံအတည်ပြုပါသည်၊ အချိန်မီ ရောက်ရှိပါမည်။"
                  : "Booking accepted. Will arrive 15 minutes prior."
                : locale === "my"
                ? "တောင်းပန်ပါသည်၊ ဤအချိန်ဇယားတွင် အခြားရက်ချိန်း ပြည့်နေပါသဖြင့် လက်မခံနိုင်ပါ။"
                : "Regretfully declined due to schedule conflict.",
          };
        }
        return b;
      })
    );
  };

  // Manual Payment Record Action (Phase 1 Payment-Ready Architecture)
  const handleRecordManualPayment = (bookingId: string, amount: number) => {
    setRecordedPayments((prev) => [
      ...prev,
      {
        bookingId,
        amount,
        method: "MANUAL_KBZPAY_TRANSFER",
        date: new Date().toLocaleTimeString(),
      },
    ]);
    setArtistBookings((prev) =>
      prev.map((b) => (b.id === bookingId ? { ...b, status: "CONFIRMED" } : b))
    );
  };

  // Format currency with MMK
  const formatMMK = (amount: number) => {
    return `${amount.toLocaleString()} ${locale === "my" ? "ကျပ်" : "MMK"}`;
  };

  return (
    <div className="flex-1 flex flex-col">
      {/* ==============================================================================
          1. TOP NAVIGATION BAR (Brand, Multi-Role Switcher, Language Toggle)
      ============================================================================== */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-ivory-300 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
          {/* Brand Logo & Name */}
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => setCurrentRoleView("client")}>
            <div className="w-11 h-11 rounded-full bg-gradient-to-tr from-gold-600 via-gold-500 to-rose-400 flex items-center justify-center shadow-md">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <div>
              <span className="text-2xl font-bold text-charcoal-900 tracking-tight block leading-tight font-burmese">
                လှလှလေး
              </span>
              <span className="text-xs uppercase tracking-widest text-gold-700 font-semibold block">
                Hla Hla Lay Beauty
              </span>
            </div>
          </div>

          {/* Center: Multi-Role View Switcher */}
          <nav className="hidden md:flex items-center bg-ivory-200/80 p-1.5 rounded-full border border-ivory-300">
            <button
              onClick={() => setCurrentRoleView("client")}
              className={`px-4 py-2 rounded-full text-xs font-semibold transition-all flex items-center gap-1.5 ${
                currentRoleView === "client"
                  ? "bg-white text-charcoal-900 shadow-sm border border-gold-500/30"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              <User className="w-3.5 h-3.5 text-gold-600" />
              {t.navClient}
            </button>
            <button
              onClick={() => setCurrentRoleView("artist")}
              className={`px-4 py-2 rounded-full text-xs font-semibold transition-all flex items-center gap-1.5 ${
                currentRoleView === "artist"
                  ? "bg-white text-charcoal-900 shadow-sm border border-gold-500/30"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              <Briefcase className="w-3.5 h-3.5 text-gold-600" />
              {t.navArtist}
            </button>
            <button
              onClick={() => setCurrentRoleView("admin")}
              className={`px-4 py-2 rounded-full text-xs font-semibold transition-all flex items-center gap-1.5 ${
                currentRoleView === "admin"
                  ? "bg-white text-charcoal-900 shadow-sm border border-gold-500/30"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              <ShieldCheck className="w-3.5 h-3.5 text-gold-600" />
              {t.navAdmin}
            </button>
          </nav>

          {/* Right: Language Switcher Toggle */}
          <div className="flex items-center gap-2">
            <div className="inline-flex rounded-lg border border-ivory-300 p-0.5 bg-ivory-100">
              <button
                onClick={() => setLocale("my")}
                className={`px-3 py-1.5 rounded-md text-xs font-bold transition-all ${
                  locale === "my"
                    ? "bg-gold-500 text-white shadow-sm"
                    : "text-charcoal-700 hover:text-charcoal-900"
                }`}
              >
                ဗမာစာ
              </button>
              <button
                onClick={() => setLocale("en")}
                className={`px-3 py-1.5 rounded-md text-xs font-bold transition-all ${
                  locale === "en"
                    ? "bg-gold-500 text-white shadow-sm"
                    : "text-charcoal-700 hover:text-charcoal-900"
                }`}
              >
                English
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* ==============================================================================
          2. CLIENT PORTAL VIEW (Main Public Marketplace)
      ============================================================================== */}
      {currentRoleView === "client" && (
        <main className="flex-1">
          {/* Hero Section */}
          <section className="relative overflow-hidden bg-gradient-to-b from-white via-ivory-100 to-ivory-200/50 py-16 sm:py-24 border-b border-ivory-300">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
              <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-rose-200/60 border border-rose-300/60 text-charcoal-900 text-xs sm:text-sm font-semibold mb-6 shadow-sm">
                <Sparkles className="w-4 h-4 text-gold-600" />
                <span>{t.heroBadge}</span>
              </div>

              <h1 className="text-3xl sm:text-5xl lg:text-6xl font-extrabold text-charcoal-900 tracking-tight max-w-4xl mx-auto leading-tight burmese-title mb-6">
                {t.heroHeadline}
              </h1>

              <p className="text-base sm:text-lg text-charcoal-700 max-w-2xl mx-auto leading-relaxed burmese-body mb-10">
                {t.heroSubheadline}
              </p>

              {/* Quick Jump Buttons */}
              <div className="flex flex-wrap items-center justify-center gap-4">
                <a
                  href="#search-section"
                  className="px-8 py-3.5 rounded-full bg-gradient-to-r from-gold-600 via-gold-500 to-gold-600 text-white font-bold text-sm shadow-md hover:shadow-lg transition-all transform hover:-translate-y-0.5 flex items-center gap-2"
                >
                  <Search className="w-4 h-4" />
                  {t.exploreBtn}
                </a>
                <button
                  onClick={() => setCurrentRoleView("artist")}
                  className="px-8 py-3.5 rounded-full bg-white text-charcoal-800 font-bold text-sm border border-ivory-400 shadow-sm hover:border-gold-500 transition-all flex items-center gap-2"
                >
                  <Briefcase className="w-4 h-4 text-gold-600" />
                  {t.navArtist}
                </button>
              </div>
            </div>
          </section>

          {/* Search & Location Filter Section */}
          <section id="search-section" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 relative z-20">
            <div className="bg-white rounded-2xl p-6 shadow-xl border border-ivory-300">
              <div className="flex items-center justify-between mb-4 border-b border-ivory-200 pb-3">
                <div className="flex items-center gap-2">
                  <Filter className="w-5 h-5 text-gold-600" />
                  <h2 className="text-base font-bold text-charcoal-900">{t.searchTitle}</h2>
                </div>
                {(selectedTownship || selectedCategory || searchKeyword) && (
                  <button
                    onClick={() => {
                      setSelectedTownship("");
                      setSelectedCategory("");
                      setSearchKeyword("");
                      setMaxBudget(600000);
                    }}
                    className="text-xs text-rose-500 hover:text-rose-600 font-semibold underline"
                  >
                    {t.resetFilterBtn}
                  </button>
                )}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {/* 1. Official Myanmar Townships Dropdown */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5 flex items-center gap-1.5">
                    <MapPin className="w-3.5 h-3.5 text-gold-600" />
                    {t.selectLocation}
                  </label>
                  <select
                    value={selectedTownship}
                    onChange={(e) => setSelectedTownship(e.target.value)}
                    className="w-full h-11 px-3 text-sm rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500 font-burmese"
                  >
                    <option value="">{t.allLocations}</option>
                    {MYANMAR_LOCATIONS.map((loc) => (
                      <option key={loc.pcode} value={loc.pcode}>
                        {loc.name_my} ({loc.name_en}) — {loc.region_my}
                      </option>
                    ))}
                  </select>
                </div>

                {/* 2. Service Category Dropdown */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5 flex items-center gap-1.5">
                    <Sparkles className="w-3.5 h-3.5 text-gold-600" />
                    {t.selectCategory}
                  </label>
                  <select
                    value={selectedCategory}
                    onChange={(e) => setSelectedCategory(e.target.value)}
                    className="w-full h-11 px-3 text-sm rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500 font-burmese"
                  >
                    <option value="">{t.allCategories}</option>
                    {SERVICE_CATEGORIES.map((cat) => (
                      <option key={cat.id} value={cat.id}>
                        {locale === "my" ? cat.name_my : cat.name_en}
                      </option>
                    ))}
                  </select>
                </div>

                {/* 3. Budget Range Filter */}
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <label className="text-xs font-bold text-charcoal-700 flex items-center gap-1">
                      <DollarSign className="w-3.5 h-3.5 text-gold-600" />
                      {t.budgetLabel}
                    </label>
                    <span className="text-xs font-semibold text-gold-700">
                      {formatMMK(maxBudget)}
                    </span>
                  </div>
                  <input
                    type="range"
                    min={100000}
                    max={600000}
                    step={25000}
                    value={maxBudget}
                    onChange={(e) => setMaxBudget(Number(e.target.value))}
                    className="w-full accent-gold-500 cursor-pointer h-2 bg-ivory-300 rounded-lg mt-3"
                  />
                </div>

                {/* 4. Text Keyword Search */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5 flex items-center gap-1.5">
                    <Search className="w-3.5 h-3.5 text-gold-600" />
                    {locale === "my" ? "အမည်ဖြင့် ရှာဖွေပါ" : "Keyword Search"}
                  </label>
                  <input
                    type="text"
                    value={searchKeyword}
                    onChange={(e) => setSearchKeyword(e.target.value)}
                    placeholder={locale === "my" ? "ပညာရှင်အမည် သို့မဟုတ် ပုံစံ..." : "Artist name or style..."}
                    className="w-full h-11 px-3 text-sm rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500 font-burmese"
                  />
                </div>
              </div>
            </div>
          </section>

          {/* Service Categories Grid */}
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
            <div className="text-center mb-10">
              <h2 className="text-2xl sm:text-3xl font-bold text-charcoal-900 mb-2 burmese-title">
                {t.categoriesSectionTitle}
              </h2>
              <p className="text-sm text-charcoal-700 burmese-body max-w-xl mx-auto">
                {t.categoriesSectionSubtitle}
              </p>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
              {SERVICE_CATEGORIES.map((cat) => {
                const isSelected = selectedCategory === cat.id;
                return (
                  <div
                    key={cat.id}
                    onClick={() => setSelectedCategory(isSelected ? "" : cat.id)}
                    className={`cursor-pointer p-4 rounded-xl text-center transition-all ${
                      isSelected
                        ? "bg-gold-500 text-white shadow-md transform -translate-y-1"
                        : "bg-white hover:bg-ivory-50 border border-ivory-300 shadow-sm"
                    }`}
                  >
                    <div
                      className={`w-12 h-12 mx-auto rounded-full flex items-center justify-center mb-3 ${
                        isSelected ? "bg-white/20 text-white" : "bg-gold-100 text-gold-700"
                      }`}
                    >
                      {cat.id === "bridal" && <Heart className="w-5 h-5" />}
                      {cat.id === "traditional_wedding" && <Crown className="w-5 h-5" />}
                      {cat.id === "event_party" && <Sparkles className="w-5 h-5" />}
                      {cat.id === "photoshoot" && <Camera className="w-5 h-5" />}
                      {cat.id === "daily_glam" && <Sun className="w-5 h-5" />}
                      {cat.id === "masterclass" && <BookOpen className="w-5 h-5" />}
                    </div>
                    <h3 className="text-xs sm:text-sm font-bold mb-1 leading-snug">
                      {locale === "my" ? cat.name_my : cat.name_en}
                    </h3>
                    <span className={`text-[11px] block ${isSelected ? "text-white/80" : "text-charcoal-700 font-medium"}`}>
                      {cat.count_label}
                    </span>
                  </div>
                );
              })}
            </div>
          </section>

          {/* Sample Artist Profiles Catalog */}
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-20">
            {/* MANDATORY EXPLICIT SAMPLE DATA NOTICE */}
            <div className="mb-8 p-4 rounded-xl bg-amber-50 border border-amber-300 flex items-start gap-3 shadow-sm">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-xs sm:text-sm font-bold text-amber-900 leading-relaxed">
                  {t.sampleDataNotice}
                </p>
                <p className="text-xs text-amber-800/80 mt-0.5">
                  Phase 1 demonstrates data architecture, search filters, and booking state workflows using sample data.
                </p>
              </div>
            </div>

            <div className="flex items-center justify-between mb-8">
              <div>
                <h2 className="text-2xl font-bold text-charcoal-900 burmese-title">
                  {t.artistsSectionTitle}
                </h2>
                <p className="text-xs sm:text-sm text-charcoal-700">
                  {filteredArtists.length} {locale === "my" ? "ဦး ရှာဖွေတွေ့ရှိပါသည်" : "artists available"}
                </p>
              </div>
            </div>

            {/* Artist Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {filteredArtists.map((artist) => (
                <div key={artist.id} className="luxury-card rounded-2xl overflow-hidden flex flex-col">
                  {/* Portfolio Preview Cover */}
                  <div className="relative h-48 bg-charcoal-800 overflow-hidden">
                    <img
                      src={artist.portfolio[0]?.media_url || artist.avatar_url}
                      alt={artist.business_name}
                      className="w-full h-full object-cover object-center transform hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />

                    {/* Explicit Sample Data Badge */}
                    <div className="absolute top-3 left-3 bg-rose-600/90 text-white text-[10px] font-bold px-2.5 py-1 rounded-full uppercase tracking-wider backdrop-blur-sm">
                      {t.sampleBadge}
                    </div>

                    {/* Verified Badge */}
                    {artist.is_verified && (
                      <div className="absolute top-3 right-3 bg-gold-500/90 text-white text-[10px] font-bold px-2.5 py-1 rounded-full flex items-center gap-1 backdrop-blur-sm shadow-sm">
                        <CheckCircle2 className="w-3 h-3" />
                        <span>{t.verifiedBadge}</span>
                      </div>
                    )}

                    {/* Location Tag */}
                    <div className="absolute bottom-3 left-3 text-white flex items-center gap-1.5 text-xs font-medium">
                      <MapPin className="w-3.5 h-3.5 text-gold-400" />
                      <span>{artist.township_name_my}၊ {artist.region_name_my}</span>
                    </div>
                  </div>

                  {/* Body Content */}
                  <div className="p-6 flex-1 flex flex-col">
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <h3 className="text-lg font-bold text-charcoal-900 leading-snug burmese-title">
                        {artist.business_name}
                      </h3>
                      <div className="flex items-center gap-1 text-gold-600 font-bold text-xs bg-gold-50 px-2 py-0.5 rounded-md border border-gold-200">
                        <Star className="w-3.5 h-3.5 fill-gold-500" />
                        <span>{artist.rating_average}</span>
                        <span className="text-charcoal-600 font-normal">({artist.total_reviews})</span>
                      </div>
                    </div>

                    <p className="text-xs text-charcoal-700 line-clamp-2 leading-relaxed mb-4 burmese-body">
                      {locale === "my" ? artist.bio_my : artist.bio_en}
                    </p>

                    {/* Service Packages Preview */}
                    <div className="space-y-1.5 mb-5 border-t border-b border-ivory-200 py-3">
                      <span className="text-[11px] uppercase tracking-wider text-charcoal-600 font-semibold block">
                        {locale === "my" ? "ဝန်ဆောင်မှု အထူးပြုများ" : "Signature Packages"}
                      </span>
                      {artist.services.slice(0, 2).map((svc) => (
                        <div key={svc.id} className="flex items-center justify-between text-xs">
                          <span className="text-charcoal-800 font-medium truncate max-w-[180px]">
                            {svc.title_my}
                          </span>
                          <span className="font-bold text-gold-700">
                            {formatMMK(svc.price_mmk)}
                          </span>
                        </div>
                      ))}
                    </div>

                    {/* Footer Info & Action */}
                    <div className="mt-auto flex items-center justify-between pt-2">
                      <div>
                        <span className="text-[11px] text-charcoal-600 block">{t.startingPrice}</span>
                        <span className="text-base font-extrabold text-charcoal-900">
                          {formatMMK(artist.starting_price_mmk)}
                        </span>
                      </div>

                      <button
                        onClick={() => handleOpenBookingModal(artist)}
                        className="px-4 py-2.5 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold text-xs shadow-sm transition-all flex items-center gap-1.5"
                      >
                        <Calendar className="w-3.5 h-3.5" />
                        {t.requestBookingBtn}
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        </main>
      )}

      {/* ==============================================================================
          3. ARTIST BUSINESS WORKSPACE VIEW (Private Artist Portal Preview)
      ============================================================================== */}
      {currentRoleView === "artist" && (
        <main className="flex-1 bg-ivory-100 py-10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            {/* Header */}
            <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm mb-8 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-1.5 text-xs font-bold text-gold-700 bg-gold-100 px-3 py-1 rounded-full mb-2">
                  <Briefcase className="w-3.5 h-3.5" />
                  <span>မေသူအောင် စတူဒီယို သီးသန့် လုပ်ငန်းခွင်</span>
                </div>
                <h1 className="text-2xl font-bold text-charcoal-900 burmese-title">
                  {t.artistWorkspaceTitle}
                </h1>
                <p className="text-xs text-charcoal-700 burmese-body">
                  {t.artistWorkspaceSubtitle}
                </p>
              </div>

              <div className="flex items-center gap-3">
                <div className="text-right">
                  <span className="text-[11px] text-charcoal-600 block">လစဉ် လက်ခံရရှိငွေ (MMK)</span>
                  <span className="text-lg font-extrabold text-gold-700">၆၃၀,၀၀၀ ကျပ်</span>
                </div>
              </div>
            </div>

            {/* AI Assistant Banner (Future Integration Preview) */}
            <div className="bg-gradient-to-r from-charcoal-900 via-charcoal-800 to-gold-900 text-white p-6 rounded-2xl shadow-lg mb-8 relative overflow-hidden">
              <div className="flex items-start gap-4 relative z-10">
                <div className="w-12 h-12 rounded-xl bg-gold-500/20 border border-gold-400/40 flex items-center justify-center flex-shrink-0">
                  <Bot className="w-6 h-6 text-gold-400" />
                </div>
                <div>
                  <div className="inline-flex items-center gap-1.5 bg-gold-400/20 text-gold-300 text-[10px] font-bold px-2 py-0.5 rounded-md mb-1 uppercase tracking-wider">
                    {locale === "my" ? "AI အသိဉာဏ် စနစ်သစ်" : "Next-Gen AI"}
                  </div>
                  <h3 className="text-lg font-bold mb-1 burmese-title">{t.aiAssistantTitle}</h3>
                  <p className="text-xs text-ivory-200 leading-relaxed max-w-2xl burmese-body">
                    {t.aiAssistantDesc}
                  </p>
                </div>
              </div>
            </div>

            {/* Incoming Bookings Table */}
            <div className="bg-white rounded-2xl border border-ivory-300 shadow-sm overflow-hidden mb-8">
              <div className="p-5 border-b border-ivory-200 flex items-center justify-between">
                <h2 className="text-base font-bold text-charcoal-900 flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-gold-600" />
                  {t.incomingBookingsTitle}
                </h2>
                <span className="text-xs bg-gold-100 text-gold-800 font-bold px-2.5 py-0.5 rounded-full">
                  {artistBookings.length} စုစုပေါင်း
                </span>
              </div>

              <div className="divide-y divide-ivory-200">
                {artistBookings.map((b) => (
                  <div key={b.id} className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 hover:bg-ivory-50/50 transition-colors">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-sm text-charcoal-900">{b.client_name}</span>
                        <span className="text-xs text-charcoal-600">({b.client_phone})</span>
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                            b.status === "REQUESTED"
                              ? "bg-amber-100 text-amber-800"
                              : b.status === "ACCEPTED"
                              ? "bg-blue-100 text-blue-800"
                              : b.status === "CONFIRMED"
                              ? "bg-emerald-100 text-emerald-800"
                              : "bg-rose-100 text-rose-800"
                          }`}
                        >
                          {b.status}
                        </span>
                      </div>
                      <p className="text-xs font-semibold text-gold-700">{b.service_title} — {formatMMK(b.total_amount_mmk)}</p>
                      <p className="text-xs text-charcoal-600 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        <span>ရက်စွဲ: {b.appointment_date} ({b.start_time}) | နေရာ: {b.venue_address}</span>
                      </p>
                      {b.client_notes && (
                        <p className="text-xs text-charcoal-700 bg-ivory-100 p-2 rounded-md italic">
                          &quot;{b.client_notes}&quot;
                        </p>
                      )}
                      {b.artist_response && (
                        <p className="text-xs text-blue-700 font-medium">
                          အကြောင်းပြန်ကြားချက်: {b.artist_response}
                        </p>
                      )}
                    </div>

                    {/* Action Buttons */}
                    <div className="flex items-center gap-2 flex-shrink-0">
                      {b.status === "REQUESTED" && (
                        <>
                          <button
                            onClick={() => handleArtistAction(b.id, "ACCEPT")}
                            className="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm flex items-center gap-1"
                          >
                            <Check className="w-3.5 h-3.5" />
                            {t.acceptBtn}
                          </button>
                          <button
                            onClick={() => handleArtistAction(b.id, "REJECT")}
                            className="px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-sm flex items-center gap-1"
                          >
                            <Ban className="w-3.5 h-3.5" />
                            {t.rejectBtn}
                          </button>
                        </>
                      )}

                      {b.status === "ACCEPTED" && (
                        <button
                          onClick={() => handleRecordManualPayment(b.id, 100000)}
                          className="px-3.5 py-1.5 rounded-lg bg-gold-500 hover:bg-gold-600 text-white font-bold text-xs shadow-sm flex items-center gap-1"
                        >
                          <DollarSign className="w-3.5 h-3.5" />
                          {locale === "my" ? "စရန်ငွေ မှတ်တမ်းတင်မည်" : "Record Deposit"}
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </main>
      )}

      {/* ==============================================================================
          4. PLATFORM ADMIN PORTAL VIEW (Preview)
      ============================================================================== */}
      {currentRoleView === "admin" && (
        <main className="flex-1 bg-ivory-100 py-10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm mb-8">
              <h1 className="text-2xl font-bold text-charcoal-900 burmese-title">{t.adminTitle}</h1>
              <p className="text-xs text-charcoal-700 burmese-body">{t.adminSubtitle}</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <UserCheck className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm">{t.adminVerifications}</h3>
                </div>
                <p className="text-2xl font-extrabold text-charcoal-900 mb-1">၃ ဦး</p>
                <p className="text-xs text-charcoal-600">စိစစ်ဆဲ ပညာရှင် အသစ်များ</p>
              </div>

              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <MapPin className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm">MIMU မြို့နယ် တည်နေရာများ</h3>
                </div>
                <p className="text-2xl font-extrabold text-charcoal-900 mb-1">၉ မြို့နယ်</p>
                <p className="text-xs text-charcoal-600">PostGIS Spatial Coordinates Active</p>
              </div>

              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <ShieldCheck className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm">{t.adminSystemStatus}</h3>
                </div>
                <div className="flex items-center gap-1.5 text-emerald-600 font-bold text-xs">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>FastAPI + PostGIS Healthy</span>
                </div>
                <p className="text-xs text-charcoal-600 mt-1">Timezone: Asia/Yangon (UTC+06:30)</p>
              </div>
            </div>
          </div>
        </main>
      )}

      {/* ==============================================================================
          5. INTERACTIVE BOOKING REQUEST MODAL DIALOG
      ============================================================================== */}
      {selectedArtistForBooking && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl border border-ivory-300 max-h-[90vh] overflow-y-auto">
            {/* Modal Header */}
            <div className="flex items-center justify-between border-b border-ivory-200 pb-4 mb-5">
              <div>
                <h3 className="text-lg font-bold text-charcoal-900 burmese-title">
                  {t.bookingModalTitle}
                </h3>
                <p className="text-xs text-gold-700 font-semibold">
                  {selectedArtistForBooking.business_name}
                </p>
              </div>
              <button
                onClick={() => setSelectedArtistForBooking(null)}
                className="w-8 h-8 rounded-full bg-ivory-200 flex items-center justify-center text-charcoal-700 hover:bg-ivory-300"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {bookingSubmittedSuccess ? (
              /* Success State */
              <div className="text-center py-6">
                <div className="w-16 h-16 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto mb-4">
                  <CheckCircle2 className="w-8 h-8" />
                </div>
                <h4 className="text-lg font-bold text-charcoal-900 mb-2 burmese-title">
                  {t.bookingSuccessTitle}
                </h4>
                <p className="text-xs text-charcoal-700 max-w-xs mx-auto mb-6 leading-relaxed burmese-body">
                  {t.bookingSuccessDesc}
                </p>

                {lastSubmittedBooking && (
                  <div className="bg-ivory-100 p-4 rounded-xl text-left text-xs space-y-1.5 mb-6 border border-ivory-300">
                    <p className="font-bold text-charcoal-900">ရက်ချိန်း မှတ်ပုံတင်အမှတ်: {lastSubmittedBooking.id}</p>
                    <p>ဝန်ဆောင်မှု: {lastSubmittedBooking.service_title}</p>
                    <p>ကျသင့်ငွေ: {formatMMK(lastSubmittedBooking.total_amount_mmk)}</p>
                    <p>ရက်စွဲ/အချိန်: {lastSubmittedBooking.appointment_date} ({lastSubmittedBooking.start_time})</p>
                    <p className="text-amber-700 font-semibold">အခြေအနေ: {t.statusRequested}</p>
                  </div>
                )}

                <button
                  onClick={() => {
                    setSelectedArtistForBooking(null);
                    setBookingSubmittedSuccess(false);
                  }}
                  className="w-full py-3 rounded-xl bg-gold-500 text-white font-bold text-sm shadow-md hover:bg-gold-600"
                >
                  အိုကေ (Close)
                </button>
              </div>
            ) : (
              /* Booking Form */
              <form onSubmit={handleBookingSubmit} className="space-y-4 text-xs font-medium">
                {/* Select Service */}
                <div>
                  <label className="block text-charcoal-700 font-bold mb-1.5">
                    {locale === "my" ? "ဝန်ဆောင်မှု ရွေးချယ်ပါ" : "Select Service"}
                  </label>
                  <select
                    value={selectedServiceId}
                    onChange={(e) => setSelectedServiceId(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                  >
                    {selectedArtistForBooking.services.map((svc) => (
                      <option key={svc.id} value={svc.id}>
                        {svc.title_my} — {formatMMK(svc.price_mmk)} ({svc.duration_minutes} မိနစ်)
                      </option>
                    ))}
                  </select>
                </div>

                {/* Client Name & Phone */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-charcoal-700 font-bold mb-1">
                      {t.clientNameLabel}
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="မစုမြတ်နိုး"
                      value={clientName}
                      onChange={(e) => setClientName(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                    />
                  </div>
                  <div>
                    <label className="block text-charcoal-700 font-bold mb-1">
                      {t.clientPhoneLabel}
                    </label>
                    <input
                      type="tel"
                      required
                      placeholder="09450011223"
                      value={clientPhone}
                      onChange={(e) => setClientPhone(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                    />
                  </div>
                </div>

                {/* Date and Time */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-charcoal-700 font-bold mb-1">
                      {t.appointmentDateLabel}
                    </label>
                    <input
                      type="date"
                      required
                      value={appointmentDate}
                      onChange={(e) => setAppointmentDate(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                    />
                  </div>
                  <div>
                    <label className="block text-charcoal-700 font-bold mb-1">
                      {t.startTimeLabel}
                    </label>
                    <input
                      type="time"
                      required
                      value={appointmentTime}
                      onChange={(e) => setAppointmentTime(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                    />
                  </div>
                </div>

                {/* Venue Preference */}
                <div>
                  <label className="block text-charcoal-700 font-bold mb-1.5">
                    {t.venueTypeLabel}
                  </label>
                  <div className="grid grid-cols-2 gap-2">
                    <button
                      type="button"
                      onClick={() => setVenueType("CLIENT_VENUE")}
                      className={`p-2.5 rounded-lg border text-center transition-all ${
                        venueType === "CLIENT_VENUE"
                          ? "bg-gold-500 text-white border-gold-500 font-bold"
                          : "border-ivory-300 text-charcoal-700"
                      }`}
                    >
                      {t.venueClient}
                    </button>
                    <button
                      type="button"
                      onClick={() => setVenueType("STUDIO")}
                      className={`p-2.5 rounded-lg border text-center transition-all ${
                        venueType === "STUDIO"
                          ? "bg-gold-500 text-white border-gold-500 font-bold"
                          : "border-ivory-300 text-charcoal-700"
                      }`}
                    >
                      {t.venueStudio}
                    </button>
                  </div>
                </div>

                {/* Address */}
                <div>
                  <label className="block text-charcoal-700 font-bold mb-1">
                    {t.venueAddressLabel}
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="အမှတ် (၁၂)၊ ကမ္ဘောဇလမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်"
                    value={venueAddress}
                    onChange={(e) => setVenueAddress(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                  />
                </div>

                {/* Notes */}
                <div>
                  <label className="block text-charcoal-700 font-bold mb-1">
                    {t.notesLabel}
                  </label>
                  <textarea
                    rows={2}
                    placeholder="သတို့သမီး မင်္ဂလာဦးနံနက်ခင်း ဝတ်စုံနှင့် လိုက်ဖက်သော မိတ်ကပ်ပုံစံ လိုချင်ပါသည်..."
                    value={clientNotes}
                    onChange={(e) => setClientNotes(e.target.value)}
                    className="w-full p-2.5 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                  />
                </div>

                {/* Submit Actions */}
                <div className="flex items-center gap-3 pt-3">
                  <button
                    type="button"
                    onClick={() => setSelectedArtistForBooking(null)}
                    className="flex-1 py-3 rounded-xl border border-ivory-400 text-charcoal-700 font-bold hover:bg-ivory-100"
                  >
                    {t.cancelBtn}
                  </button>
                  <button
                    type="submit"
                    className="flex-1 py-3 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold shadow-md"
                  >
                    {t.submitRequestBtn}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* ==============================================================================
          6. FOOTER
      ============================================================================== */}
      <footer className="bg-charcoal-950 text-ivory-300 py-12 border-t border-charcoal-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6 pb-8 border-b border-charcoal-800 text-center md:text-left">
            <div>
              <div className="flex items-center justify-center md:justify-start gap-2 mb-2">
                <Sparkles className="w-5 h-5 text-gold-500" />
                <span className="text-xl font-bold text-white tracking-tight font-burmese">
                  လှလှလေး (Hla Hla Lay)
                </span>
              </div>
              <p className="text-xs text-ivory-400 max-w-sm leading-relaxed burmese-body">
                {t.brandTagline}
              </p>
            </div>

            <div className="text-xs text-ivory-400 space-y-1">
              <p className="text-white font-semibold">{t.footerLocation}</p>
              <p>အချိန်ဇုန်: Asia/Yangon (UTC+06:30) | ငွေကြေး: MMK (ကျပ်)</p>
            </div>
          </div>

          <div className="pt-6 text-center text-[11px] text-ivory-400">
            <p>{t.footerRights}</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
