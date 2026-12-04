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
  Ban,
  Upload,
  Shield,
  ShieldAlert,
  Globe,
  Instagram,
  FileText,
  History,
  Lock,
  Unlock,
  Trash2,
  ExternalLink,
  PlusCircle,
  AlertCircle
} from "lucide-react";

import {
  MYANMAR_LOCATIONS,
  SERVICE_CATEGORIES,
  CANONICAL_PORTFOLIO_CATEGORIES,
  SAMPLE_ARTISTS,
  INITIAL_DEMO_BOOKINGS,
  INITIAL_DEMO_APPLICATIONS,
  INITIAL_DEMO_CONSENTS,
  INITIAL_DEMO_AUDIT_LOGS,
  ArtistProfile,
  BookingItem,
} from "@/lib/sample-data";
import {
  SocialLink,
  PortfolioPhoto,
  PhotoConsent,
  ArtistApplication,
  AuditLog,
  validateSocialUrl
} from "@/lib/api";
import { translations, Locale } from "@/lib/i18n/translations";

export default function HomePage() {
  const [locale, setLocale] = useState<Locale>("my");
  const [currentRoleView, setCurrentRoleView] = useState<"client" | "artist" | "admin">("client");
  
  // Phase 2 Dynamic State Stores
  const [allArtists, setAllArtists] = useState<ArtistProfile[]>(SAMPLE_ARTISTS);
  const [clientConsents, setClientConsents] = useState<PhotoConsent[]>(INITIAL_DEMO_CONSENTS);
  const [applications, setApplications] = useState<ArtistApplication[]>(INITIAL_DEMO_APPLICATIONS);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>(INITIAL_DEMO_AUDIT_LOGS);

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

  // Phase 2 Modals and Workspaces State
  const [viewingArtistDetail, setViewingArtistDetail] = useState<ArtistProfile | null>(null);
  const [isApplyingArtist, setIsApplyingArtist] = useState<boolean>(false);
  const [isAddingSocialLink, setIsAddingSocialLink] = useState<boolean>(false);
  const [isUploadingPhoto, setIsUploadingPhoto] = useState<boolean>(false);
  const [selectedPortfolioFilter, setSelectedPortfolioFilter] = useState<string>("");
  const [adminAppStatusFilter, setAdminAppStatusFilter] = useState<string>("ALL");

  // New Social Link Form State
  const [newSocialPlatform, setNewSocialPlatform] = useState<string>("INSTAGRAM");
  const [newSocialUrl, setNewSocialUrl] = useState<string>("");
  const [newSocialDisplayName, setNewSocialDisplayName] = useState<string>("");
  const [socialUrlError, setSocialUrlError] = useState<string>("");

  // New Portfolio Photo Form State
  const [newPhotoCategory, setNewPhotoCategory] = useState<string>("bridal");
  const [newPhotoUrl, setNewPhotoUrl] = useState<string>("");
  const [newPhotoCaptionMy, setNewPhotoCaptionMy] = useState<string>("");
  const [newPhotoCaptionEn, setNewPhotoCaptionEn] = useState<string>("");
  const [newPhotoTags, setNewPhotoTags] = useState<string>("");
  const [newPhotoIsClient, setNewPhotoIsClient] = useState<boolean>(true);

  // New Artist Application Form State
  const [appFullName, setAppFullName] = useState<string>("");
  const [appPhone, setAppPhone] = useState<string>("");
  const [appEmail, setAppEmail] = useState<string>("");
  const [appBusinessName, setAppBusinessName] = useState<string>("");
  const [appTownshipPcode, setAppTownshipPcode] = useState<string>("MMR013006");
  const [appStudioAddress, setAppStudioAddress] = useState<string>("");
  const [appExperienceYears, setAppExperienceYears] = useState<number>(3);
  const [appBioMy, setAppBioMy] = useState<string>("");
  const [appNrcUrl, setAppNrcUrl] = useState<string>("");
  const [appPortfolioUrls, setAppPortfolioUrls] = useState<string>("");
  const [appSubmittedMsg, setAppSubmittedMsg] = useState<string>("");

  const t = translations[locale];

  // Active Artist for Artist Workspace (May Thu Aung)
  const activeArtist = allArtists[0];

  // Filtered Artists Memo (HARD RULE: Only APPROVED artists appear in public search)
  const filteredArtists = useMemo(() => {
    return allArtists
      .filter((artist) => artist.status === "APPROVED")
      .filter((artist) => {
        if (selectedTownship && artist.township_pcode !== selectedTownship) {
          return false;
        }
        if (selectedCategory) {
          const hasCategory =
            artist.services.some((s) => s.category_id === selectedCategory) ||
            artist.portfolio.some((p) => p.category_id === selectedCategory && p.is_public);
          if (!hasCategory) return false;
        }
        if (artist.starting_price_mmk > maxBudget) {
          return false;
        }
        if (searchKeyword.trim()) {
          const query = searchKeyword.toLowerCase();
          const matchesName = artist.business_name.toLowerCase().includes(query);
          const matchesBio =
            artist.bio_my.toLowerCase().includes(query) ||
            (artist.bio_en && artist.bio_en.toLowerCase().includes(query));
          const matchesLocation = artist.township_name_my.toLowerCase().includes(query);
          if (!matchesName && !matchesBio && !matchesLocation) return false;
        }
        return true;
      });
  }, [allArtists, selectedTownship, selectedCategory, maxBudget, searchKeyword]);

  // Handle Booking Request Submission
  const handleOpenBookingModal = (artist: ArtistProfile) => {
    setSelectedArtistForBooking(artist);
    setSelectedServiceId(artist.services[0]?.id || "");
    setBookingSubmittedSuccess(false);
  };

  const handleBookingSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedArtistForBooking) return;

    const chosenService =
      selectedArtistForBooking.services.find((s) => s.id === selectedServiceId) ||
      selectedArtistForBooking.services[0];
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
      venue_address:
        venueAddress ||
        (venueType === "STUDIO"
          ? selectedArtistForBooking.studio_address
          : "ရန်ကုန်မြို့နယ်အတွင်း"),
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

  // Manual Payment Record Action
  const handleRecordManualPayment = (bookingId: string, amount: number) => {
    setRecordedPayments((prev) => [
      ...prev,
      {
        bookingId,
        amount,
        method: "MANUAL_VERIFIED",
        date: new Date().toISOString(),
      },
    ]);
    setArtistBookings((prev) =>
      prev.map((b) => (b.id === bookingId ? { ...b, status: "CONFIRMED" } : b))
    );
  };

  // ==============================================================================
  // PHASE 2 ACTIONS: CLIENT PRIVACY CONSENT ENGINE
  // ==============================================================================
  const handleConsentAction = (consentId: string, action: "APPROVE" | "REJECT" | "REVOKE") => {
    const targetConsent = clientConsents.find((c) => c.id === consentId);
    if (!targetConsent) return;

    const newStatus = action === "APPROVE" ? "APPROVED" : action === "REJECT" ? "REJECTED" : "REVOKED";
    const nowIso = new Date().toISOString();

    // 1. Update Consent in state
    setClientConsents((prev) =>
      prev.map((c) =>
        c.id === consentId
          ? {
              ...c,
              consent_status: newStatus,
              responded_at: action !== "REVOKE" ? nowIso : c.responded_at,
              revoked_at: action === "REVOKE" ? nowIso : null,
              revocation_reason: action === "REVOKE" ? "Client requested immediate image privacy withdrawal" : null,
            }
          : c
      )
    );

    // 2. IMMEDIATE PUBLIC EFFECT: If REVOKE or REJECT, instantly set photo is_public = false!
    // If APPROVE, set is_public = true!
    setAllArtists((prev) =>
      prev.map((artist) => {
        if (artist.id === targetConsent.artist_id) {
          return {
            ...artist,
            portfolio: artist.portfolio.map((photo) => {
              if (photo.id === targetConsent.photo_id) {
                return {
                  ...photo,
                  is_public: action === "APPROVE",
                  consent_status: newStatus,
                };
              }
              return photo;
            }),
          };
        }
        return artist;
      })
    );

    // 3. Record in Audit Log
    const logEntry: AuditLog = {
      id: `log-${Date.now().toString().slice(-6)}`,
      actor_user_id: targetConsent.client_id,
      action: `PHOTO_CONSENT_${newStatus}`,
      target_type: "portfolio_photo_consent",
      target_id: consentId,
      details: `Client ${targetConsent.client_name} performed ${action} on photo ${targetConsent.photo_id}. Public visibility set to ${action === "APPROVE"}.`,
      created_at: nowIso,
    };
    setAuditLogs((prev) => [logEntry, ...prev]);
  };

  // ==============================================================================
  // PHASE 2 ACTIONS: SOCIAL MEDIA LINKS (RULE: is_verified DEFAULTS TO FALSE)
  // ==============================================================================
  const handleAddSocialLink = (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateSocialUrl(newSocialPlatform, newSocialUrl)) {
      setSocialUrlError(
        locale === "my"
          ? `လင့်ခ် ပုံစံမမှန်ပါ။ ဥပမာ https://${newSocialPlatform.toLowerCase()}.com/username`
          : `Invalid URL format for platform ${newSocialPlatform}.`
      );
      return;
    }
    setSocialUrlError("");

    const newLink: SocialLink = {
      id: `soc-${Date.now().toString().slice(-6)}`,
      artist_id: activeArtist.id,
      platform: newSocialPlatform as any,
      url: newSocialUrl.trim(),
      display_name: newSocialDisplayName.trim() || newSocialUrl.trim().split("/").pop() || newSocialPlatform,
      is_verified: false, // MANDATORY RULE: Never auto-verified
      sort_order: (activeArtist.social_links?.length || 0) + 1,
    };

    setAllArtists((prev) =>
      prev.map((artist) =>
        artist.id === activeArtist.id
          ? {
              ...artist,
              social_links: [...(artist.social_links || []), newLink],
            }
          : artist
      )
    );

    setNewSocialUrl("");
    setNewSocialDisplayName("");
    setIsAddingSocialLink(false);
  };

  const handleDeleteSocialLink = (linkId: string) => {
    setAllArtists((prev) =>
      prev.map((artist) =>
        artist.id === activeArtist.id
          ? {
              ...artist,
              social_links: (artist.social_links || []).filter((l) => l.id !== linkId),
            }
          : artist
      )
    );
  };

  // ==============================================================================
  // PHASE 2 ACTIONS: PORTFOLIO PHOTO UPLOAD (RULE: PRIVATE STORAGE FOR CLIENT PHOTOS)
  // ==============================================================================
  const handleUploadPhoto = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPhotoUrl.trim()) return;

    const photoId = `p-${Date.now().toString().slice(-6)}`;
    const newPhoto: PortfolioPhoto = {
      id: photoId,
      artist_id: activeArtist.id,
      category_id: newPhotoCategory,
      media_url: newPhotoUrl.trim(),
      caption_my: newPhotoCaptionMy.trim() || "မိတ်ကပ်လက်ရာ အသစ် [Sample]",
      caption_en: newPhotoCaptionEn.trim() || "New Artistry Showcase [Sample]",
      service_tags: newPhotoTags.trim() || "Glam, Artistry",
      is_client_photo: newPhotoIsClient,
      client_id: newPhotoIsClient ? "u-client-001" : null,
      booking_id: newPhotoIsClient ? "demo-book-001" : null,
      is_public: !newPhotoIsClient, // STRICT RULE: Private by default for client photos!
      is_featured: false,
      sort_order: (activeArtist.portfolio?.length || 0) + 1,
      consent_status: newPhotoIsClient ? "PENDING" : null,
      created_at: new Date().toISOString(),
    };

    // Update Artist Portfolio
    setAllArtists((prev) =>
      prev.map((artist) =>
        artist.id === activeArtist.id
          ? {
              ...artist,
              portfolio: [newPhoto, ...(artist.portfolio || [])],
            }
          : artist
      )
    );

    // If client photo, automatically generate consent request for client inbox
    if (newPhotoIsClient) {
      const consentId = `con-${Date.now().toString().slice(-6)}`;
      const newConsent: PhotoConsent = {
        id: consentId,
        photo_id: photoId,
        photo_url: newPhotoUrl.trim(),
        artist_id: activeArtist.id,
        artist_name: activeArtist.business_name,
        client_id: "u-client-001",
        client_name: "မစုမြတ်နိုး (Su Myat Noe)",
        booking_id: "demo-book-001",
        consent_status: "PENDING",
        consent_version: "v1.0-2026",
        policy_reference: "Myanmar Beauty & Client Image Privacy Policy 2026",
        requested_at: new Date().toISOString(),
      };
      setClientConsents((prev) => [newConsent, ...prev]);
    }

    // Reset Form
    setNewPhotoUrl("");
    setNewPhotoCaptionMy("");
    setNewPhotoCaptionEn("");
    setNewPhotoTags("");
    setIsUploadingPhoto(false);
  };

  // ==============================================================================
  // PHASE 2 ACTIONS: ARTIST REGISTRATION & ADMIN REVIEW LIFECYCLE
  // ==============================================================================
  const handleSubmitApplication = (e: React.FormEvent) => {
    e.preventDefault();
    const township = MYANMAR_LOCATIONS.find((l) => l.pcode === appTownshipPcode) || MYANMAR_LOCATIONS[0];
    const appId = `app-${Date.now().toString().slice(-6)}`;
    const artistId = `art-${Date.now().toString().slice(-6)}`;

    const newApp: ArtistApplication = {
      id: appId,
      artist_id: artistId,
      user_id: `u-applicant-${Date.now().toString().slice(-4)}`,
      status: "PENDING_REVIEW",
      full_name: appFullName.trim(),
      phone_number: appPhone.trim(),
      email: appEmail.trim() || null,
      business_name: appBusinessName.trim(),
      township_pcode: township.pcode,
      township_name_my: township.name_my,
      experience_years: appExperienceYears,
      bio_my: appBioMy.trim(),
      nrc_or_id_document_url: appNrcUrl.trim() || "https://storage.hlahlalay.internal/id-docs/sample-nrc.jpg",
      portfolio_sample_urls: appPortfolioUrls.trim() || null,
      submitted_at: new Date().toISOString(),
    };

    setApplications((prev) => [newApp, ...prev]);

    // Also register in artists store with status PENDING_REVIEW (Hard rule: excluded from public search)
    const newArtistProfile: ArtistProfile = {
      id: artistId,
      business_name: appBusinessName.trim(),
      slug: appBusinessName.toLowerCase().replace(/\s+/g, "-"),
      status: "PENDING_REVIEW",
      bio_my: appBioMy.trim(),
      bio_en: "Applicant awaiting review",
      experience_years: appExperienceYears,
      township_pcode: township.pcode,
      township_name_my: township.name_my,
      township_name_en: township.name_en,
      region_name_my: township.region_my,
      region_name_en: township.region_en,
      studio_address: appStudioAddress.trim() || `${township.name_my}၊ ရန်ကုန်`,
      travels_to_client: true,
      is_verified: false,
      is_sample: false,
      sample_notice_my: "",
      rating_average: 5.0,
      total_reviews: 0,
      starting_price_mmk: 150000,
      avatar_url: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=400&q=80",
      services: [
        {
          id: `s-${Date.now().toString().slice(-6)}`,
          category_id: "bridal",
          title_my: "သတို့သမီး မိတ်ကပ် အလှဆင်ခြင်း",
          title_en: "Signature Bridal Styling",
          price_mmk: 250000,
          duration_minutes: 120,
          includes_hair: true,
        },
      ],
      social_links: [],
      portfolio: [],
    };

    setAllArtists((prev) => [...prev, newArtistProfile]);

    // Record submission in audit log
    const logEntry: AuditLog = {
      id: `log-${Date.now().toString().slice(-6)}`,
      actor_user_id: newApp.user_id,
      action: "ARTIST_APPLICATION_SUBMITTED",
      target_type: "artist_application",
      target_id: appId,
      details: `New artist application submitted by ${newApp.full_name} for business '${newApp.business_name}'`,
      created_at: new Date().toISOString(),
    };
    setAuditLogs((prev) => [logEntry, ...prev]);

    setAppSubmittedMsg(
      locale === "my"
        ? "လျှောက်လွှာ တင်သွင်းပြီးပါပြီ။ စီမံခန့်ခွဲသူမှ စိစစ်ပြီး အတည်ပြုပေးပါမည်။"
        : "Application submitted. Awaiting administrative review."
    );
    setTimeout(() => {
      setIsApplyingArtist(false);
      setAppSubmittedMsg("");
    }, 2000);
  };

  const handleAdminAppAction = (appId: string, action: "APPROVE" | "REJECT" | "REQUEST_MORE_INFO") => {
    const targetApp = applications.find((a) => a.id === appId);
    if (!targetApp) return;

    const newStatus =
      action === "APPROVE" ? "APPROVED" : action === "REJECT" ? "REJECTED" : "NEEDS_MORE_INFORMATION";
    const nowIso = new Date().toISOString();

    // 1. Update application
    setApplications((prev) =>
      prev.map((a) =>
        a.id === appId
          ? {
              ...a,
              status: newStatus,
              reviewed_at: nowIso,
              admin_reviewer_id: "u-admin-001",
              admin_decision_notes:
                action === "REQUEST_MORE_INFO"
                  ? "ကျေးဇူးပြု၍ NRC ကျောဘက်ဓာတ်ပုံ ထပ်မံဖြည့်စွက်ပေးပါရန်။"
                  : `Admin decision: ${action}`,
            }
          : a
      )
    );

    // 2. Update Artist Status (If APPROVED, artist now appears in public search!)
    setAllArtists((prev) =>
      prev.map((artist) => {
        if (artist.id === targetApp.artist_id) {
          return {
            ...artist,
            status: newStatus,
            is_verified: action === "APPROVE",
          };
        }
        return artist;
      })
    );

    // 3. Record in Audit Log
    const logEntry: AuditLog = {
      id: `log-${Date.now().toString().slice(-6)}`,
      actor_user_id: "u-admin-001",
      action: `APPLICATION_${action}`,
      target_type: "artist_application",
      target_id: appId,
      details: `Admin transitioned application ${appId} (${targetApp.business_name}) to ${newStatus}.`,
      created_at: nowIso,
    };
    setAuditLogs((prev) => [logEntry, ...prev]);
  };

  // Format currency with MMK
  const formatMMK = (amount: number) => {
    return `${amount.toLocaleString()} ${locale === "my" ? "ကျပ်" : "MMK"}`;
  };

  return (
    <div className="flex-1 flex flex-col min-h-screen">
      {/* ==============================================================================
          1. TOP NAVIGATION BAR (Brand, Multi-Role Switcher, Language Toggle)
      ============================================================================== */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-ivory-300 shadow-xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-18 flex items-center justify-between gap-4">
          {/* Logo / Brand Name */}
          <div
            className="flex items-center gap-3 cursor-pointer"
            onClick={() => setCurrentRoleView("client")}
          >
            <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-gold-600 to-rose-400 flex items-center justify-center text-white shadow-sm">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <span className="text-xl sm:text-2xl font-extrabold tracking-tight text-charcoal-900 font-burmese block">
                {t.brandName}
              </span>
              <span className="text-[10px] text-charcoal-600 block -mt-1 font-medium">
                {t.brandTagline}
              </span>
            </div>
          </div>

          {/* User Experience Role Switcher */}
          <nav className="flex items-center p-1 bg-ivory-200/80 rounded-xl border border-ivory-300 text-xs font-semibold">
            <button
              onClick={() => setCurrentRoleView("client")}
              className={`px-3 py-1.5 rounded-lg transition-all ${
                currentRoleView === "client"
                  ? "bg-white text-gold-700 shadow-xs font-bold"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              {t.navClient}
            </button>
            <button
              onClick={() => setCurrentRoleView("artist")}
              className={`px-3 py-1.5 rounded-lg transition-all ${
                currentRoleView === "artist"
                  ? "bg-white text-gold-700 shadow-xs font-bold"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              {t.navArtist}
            </button>
            <button
              onClick={() => setCurrentRoleView("admin")}
              className={`px-3 py-1.5 rounded-lg transition-all ${
                currentRoleView === "admin"
                  ? "bg-white text-gold-700 shadow-xs font-bold"
                  : "text-charcoal-700 hover:text-charcoal-900"
              }`}
            >
              {t.navAdmin}
            </button>
          </nav>

          {/* Language Toggle (Burmese Primary / English Secondary) */}
          <div className="flex items-center gap-2">
            <div className="flex rounded-lg border border-ivory-300 overflow-hidden text-xs font-bold">
              <button
                onClick={() => setLocale("my")}
                className={`px-2.5 py-1 transition-colors ${
                  locale === "my"
                    ? "bg-gold-500 text-white font-extrabold"
                    : "bg-white text-charcoal-700 hover:bg-ivory-100"
                }`}
              >
                မြန်မာ
              </button>
              <button
                onClick={() => setLocale("en")}
                className={`px-2.5 py-1 transition-colors ${
                  locale === "en"
                    ? "bg-gold-500 text-white font-extrabold"
                    : "bg-white text-charcoal-700 hover:bg-ivory-100"
                }`}
              >
                EN
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* ==============================================================================
          2. CLIENT DISCOVERY & PRIVACY VIEW
      ============================================================================== */}
      {currentRoleView === "client" && (
        <main className="flex-1 bg-ivory-50/50">
          {/* Hero Section */}
          <section className="relative overflow-hidden bg-gradient-to-b from-ivory-200 via-ivory-100 to-ivory-50 pt-12 pb-16 border-b border-ivory-300">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-gold-100 border border-gold-300 text-gold-800 text-xs font-bold mb-6">
                <Crown className="w-3.5 h-3.5 text-gold-600" />
                <span>{t.heroBadge}</span>
              </div>

              <h1 className="text-3xl sm:text-5xl font-black text-charcoal-900 max-w-4xl mx-auto leading-tight sm:leading-tight mb-4 burmese-title">
                {t.heroHeadline}
              </h1>

              <p className="text-sm sm:text-base text-charcoal-700 max-w-2xl mx-auto leading-relaxed mb-8 burmese-body">
                {t.heroSubheadline}
              </p>

              <div className="flex flex-wrap items-center justify-center gap-3">
                <a
                  href="#search-section"
                  className="px-6 py-3 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold text-sm shadow-md transition-all hover:scale-102 flex items-center gap-2"
                >
                  <Search className="w-4 h-4" />
                  <span>{t.exploreBtn}</span>
                </a>
                <button
                  onClick={() => setIsApplyingArtist(true)}
                  className="px-6 py-3 rounded-xl bg-white hover:bg-ivory-100 text-charcoal-900 border border-ivory-300 font-bold text-sm shadow-xs transition-all flex items-center gap-2"
                >
                  <Briefcase className="w-4 h-4 text-gold-600" />
                  <span>{locale === "my" ? "မိတ်ကပ်ပညာရှင် လျှောက်ထားမည်" : "Join as Makeup Artist"}</span>
                </button>
              </div>
            </div>
          </section>

          {/* ==============================================================================
              MANDATORY CLIENT PHOTO PRIVACY & CONSENT INBOX (PHASE 2 SPECIALTY)
          ============================================================================== */}
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-6 mb-12 relative z-20">
            <div className="bg-white rounded-2xl border border-rose-200/80 shadow-md p-6 bg-gradient-to-r from-white via-rose-50/20 to-white">
              <div className="flex flex-col md:flex-row md:items-center justify-between pb-4 border-b border-ivory-200 gap-3">
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 rounded-xl bg-rose-100 text-rose-600 flex items-center justify-center flex-shrink-0">
                    <Shield className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="text-base font-bold text-charcoal-900 flex items-center gap-2 burmese-title">
                      {t.photoPrivacyTitle}
                      <span className="text-[11px] bg-rose-100 text-rose-700 px-2 py-0.5 rounded-full font-bold">
                        {clientConsents.length} တောင်းဆိုမှု
                      </span>
                    </h2>
                    <p className="text-xs text-charcoal-600 burmese-body">
                      {t.photoPrivacyDesc}
                    </p>
                  </div>
                </div>

                <div className="text-xs text-charcoal-600 bg-ivory-100 px-3 py-1.5 rounded-lg border border-ivory-300 flex items-center gap-1.5">
                  <Lock className="w-3.5 h-3.5 text-gold-600" />
                  <span>စနစ်အသိအမှတ်ပြု: Myanmar Beauty Privacy Policy 2026</span>
                </div>
              </div>

              {/* Consent Cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                {clientConsents.map((consent) => (
                  <div
                    key={consent.id}
                    className="p-4 rounded-xl border border-ivory-300 bg-ivory-50 flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between"
                  >
                    <div className="flex items-center gap-3">
                      <img
                        src={consent.photo_url}
                        alt="Client Consent Preview"
                        className="w-16 h-16 rounded-xl object-cover border border-ivory-300 flex-shrink-0"
                      />
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-bold text-charcoal-900">
                            {consent.artist_name}
                          </span>
                          {consent.consent_status === "APPROVED" && (
                            <span className="text-[10px] bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded-md flex items-center gap-1">
                              <Unlock className="w-3 h-3" />
                              {t.consentApproved}
                            </span>
                          )}
                          {consent.consent_status === "PENDING" && (
                            <span className="text-[10px] bg-amber-100 text-amber-800 font-bold px-2 py-0.5 rounded-md flex items-center gap-1">
                              <Clock className="w-3 h-3" />
                              {t.consentPending}
                            </span>
                          )}
                          {consent.consent_status === "REVOKED" && (
                            <span className="text-[10px] bg-rose-100 text-rose-800 font-bold px-2 py-0.5 rounded-md flex items-center gap-1">
                              <Lock className="w-3 h-3" />
                              {t.consentRevoked}
                            </span>
                          )}
                        </div>
                        <p className="text-[11px] text-charcoal-600">
                          ဖောက်သည်: <strong className="text-charcoal-900">{consent.client_name}</strong>
                        </p>
                        <p className="text-[10px] text-charcoal-600">
                          တောင်းဆိုသည့်ရက်: {consent.requested_at.slice(0, 10)}
                        </p>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex sm:flex-col gap-2 w-full sm:w-auto">
                      {consent.consent_status === "PENDING" && (
                        <>
                          <button
                            onClick={() => handleConsentAction(consent.id, "APPROVE")}
                            className="flex-1 sm:flex-initial px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold shadow-xs flex items-center justify-center gap-1"
                          >
                            <Check className="w-3 h-3" />
                            {t.approveConsentBtn}
                          </button>
                          <button
                            onClick={() => handleConsentAction(consent.id, "REJECT")}
                            className="flex-1 sm:flex-initial px-3 py-1.5 bg-white border border-rose-300 text-rose-700 hover:bg-rose-50 rounded-lg text-xs font-bold"
                          >
                            {t.rejectConsentBtn}
                          </button>
                        </>
                      )}

                      {consent.consent_status === "APPROVED" && (
                        <button
                          onClick={() => handleConsentAction(consent.id, "REVOKE")}
                          className="w-full px-3 py-1.5 bg-rose-50 hover:bg-rose-100 border border-rose-300 text-rose-700 rounded-lg text-xs font-bold flex items-center justify-center gap-1"
                          title={t.consentRevokeWarning}
                        >
                          <Lock className="w-3 h-3" />
                          {t.revokeConsentBtn}
                        </button>
                      )}

                      {consent.consent_status === "REVOKED" && (
                        <button
                          onClick={() => handleConsentAction(consent.id, "APPROVE")}
                          className="w-full px-3 py-1.5 bg-ivory-200 hover:bg-ivory-300 text-charcoal-800 rounded-lg text-xs font-bold"
                        >
                          {locale === "my" ? "ပြန်လည် ခွင့်ပြုမည်" : "Re-Approve"}
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>

          {/* Search and Discovery Filter Section */}
          <section id="search-section" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-12">
            <div className="bg-white p-6 sm:p-8 rounded-3xl border border-ivory-300 shadow-md">
              <div className="flex items-center gap-2 mb-6">
                <Search className="w-5 h-5 text-gold-600" />
                <h2 className="text-lg sm:text-xl font-bold text-charcoal-900 burmese-title">
                  {t.searchTitle}
                </h2>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {/* 1. Township Dropdown (MIMU Standard) */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5">
                    {t.selectLocation}
                  </label>
                  <div className="relative">
                    <MapPin className="w-4 h-4 text-charcoal-600 absolute left-3 top-3" />
                    <select
                      value={selectedTownship}
                      onChange={(e) => setSelectedTownship(e.target.value)}
                      className="w-full h-10 pl-9 pr-3 rounded-xl border border-ivory-300 bg-ivory-50 text-xs text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500 font-medium"
                    >
                      <option value="">{t.allLocations}</option>
                      {MYANMAR_LOCATIONS.map((loc) => (
                        <option key={loc.pcode} value={loc.pcode}>
                          {loc.name_my} ({loc.name_en}) — {loc.region_my}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* 2. Service Category */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5">
                    {t.selectCategory}
                  </label>
                  <div className="relative">
                    <Sparkles className="w-4 h-4 text-charcoal-600 absolute left-3 top-3" />
                    <select
                      value={selectedCategory}
                      onChange={(e) => setSelectedCategory(e.target.value)}
                      className="w-full h-10 pl-9 pr-3 rounded-xl border border-ivory-300 bg-ivory-50 text-xs text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500 font-medium"
                    >
                      <option value="">{t.allCategories}</option>
                      {SERVICE_CATEGORIES.map((cat) => (
                        <option key={cat.id} value={cat.id}>
                          {locale === "my" ? cat.name_my : cat.name_en}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* 3. Budget Range Slider (MMK) */}
                <div>
                  <div className="flex items-center justify-between text-xs font-bold text-charcoal-700 mb-1.5">
                    <span>{t.budgetLabel}</span>
                    <span className="text-gold-700 font-extrabold">{formatMMK(maxBudget)}</span>
                  </div>
                  <input
                    type="range"
                    min="100000"
                    max="600000"
                    step="50000"
                    value={maxBudget}
                    onChange={(e) => setMaxBudget(Number(e.target.value))}
                    className="w-full accent-gold-500 cursor-pointer h-2 bg-ivory-300 rounded-lg mt-3"
                  />
                </div>

                {/* 4. Keyword / Artist Search */}
                <div>
                  <label className="block text-xs font-bold text-charcoal-700 mb-1.5">
                    {locale === "my" ? "အမည် သို့မဟုတ် သော့ချက်စကားလုံး" : "Artist Name or Keyword"}
                  </label>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      placeholder={locale === "my" ? "ဥပမာ - မေသူအောင်၊ ဗဟန်း..." : "e.g. May Thu Aung..."}
                      value={searchKeyword}
                      onChange={(e) => setSearchKeyword(e.target.value)}
                      className="w-full h-10 px-3 rounded-xl border border-ivory-300 bg-ivory-50 text-xs text-charcoal-900 focus:outline-none focus:ring-2 focus:ring-gold-500"
                    />
                    {(selectedTownship || selectedCategory || maxBudget < 600000 || searchKeyword) && (
                      <button
                        onClick={() => {
                          setSelectedTownship("");
                          setSelectedCategory("");
                          setMaxBudget(600000);
                          setSearchKeyword("");
                        }}
                        className="px-3 h-10 rounded-xl bg-ivory-200 hover:bg-ivory-300 text-charcoal-700 text-xs font-bold transition-colors"
                        title={t.resetFilterBtn}
                      >
                        <X className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Canonical Service Categories Section */}
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-16">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-8">
              <div>
                <h2 className="text-xl sm:text-2xl font-bold text-charcoal-900 burmese-title">
                  {t.categoriesSectionTitle}
                </h2>
                <p className="text-xs text-charcoal-600 mt-1 burmese-body">
                  {t.categoriesSectionSubtitle}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4">
              {SERVICE_CATEGORIES.map((cat) => {
                const isSelected = selectedCategory === cat.id;
                return (
                  <div
                    key={cat.id}
                    onClick={() => setSelectedCategory(isSelected ? "" : cat.id)}
                    className={`p-4 rounded-2xl border cursor-pointer transition-all text-center flex flex-col items-center justify-center ${
                      isSelected
                        ? "bg-gold-500 text-white border-gold-600 shadow-md transform -translate-y-1"
                        : "bg-white text-charcoal-900 border-ivory-300 hover:border-gold-300 hover:shadow-xs"
                    }`}
                  >
                    <div
                      className={`w-10 h-10 rounded-full flex items-center justify-center mb-2.5 ${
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
            <div className="mb-8 p-4 rounded-xl bg-amber-50 border border-amber-300 flex items-start gap-3 shadow-xs">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
              <div>
                <span className="text-xs font-bold text-amber-900 block mb-0.5">
                  {t.sampleBadge}
                </span>
                <p className="text-xs text-amber-800 leading-relaxed burmese-body">
                  {t.sampleDataNotice}
                </p>
              </div>
            </div>

            <div className="flex items-center justify-between mb-8">
              <div>
                <h2 className="text-xl sm:text-2xl font-bold text-charcoal-900 burmese-title">
                  {t.artistsSectionTitle}
                </h2>
                <p className="text-xs text-charcoal-600 mt-1 burmese-body">
                  {t.artistsSectionSubtitle} ({filteredArtists.length} ဦး ရှာတွေ့သည်)
                </p>
              </div>
            </div>

            {filteredArtists.length === 0 ? (
              <div className="text-center py-16 bg-white rounded-3xl border border-ivory-300 p-8">
                <Search className="w-10 h-10 text-charcoal-600 mx-auto mb-3" />
                <h3 className="text-base font-bold text-charcoal-800 mb-1">
                  {locale === "my" ? "ကိုက်ညီသော မိတ်ကပ်ပညာရှင် မတွေ့ရှိပါ" : "No artists match your criteria"}
                </h3>
                <p className="text-xs text-charcoal-600 mb-4">
                  {locale === "my" ? "ရှာဖွေမှု အချက်အလက်များကို ပြောင်းလဲ၍ ထပ်မံကြိုးစားကြည့်ပါ" : "Try resetting filters"}
                </p>
                <button
                  onClick={() => {
                    setSelectedTownship("");
                    setSelectedCategory("");
                    setMaxBudget(600000);
                    setSearchKeyword("");
                  }}
                  className="px-4 py-2 bg-gold-500 text-white font-bold text-xs rounded-xl"
                >
                  {t.resetFilterBtn}
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 sm:gap-8">
                {filteredArtists.map((artist) => (
                  <div
                    key={artist.id}
                    className="bg-white rounded-3xl border border-ivory-300 shadow-md hover:shadow-lg transition-all overflow-hidden flex flex-col"
                  >
                    {/* Header Cover & Avatar */}
                    <div className="relative h-44 bg-charcoal-800 overflow-hidden">
                      <img
                        src={
                          artist.cover_photo_url ||
                          artist.portfolio[0]?.media_url ||
                          "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80"
                        }
                        alt={artist.business_name}
                        className="w-full h-full object-cover opacity-85"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />

                      {/* Top Badges */}
                      <div className="absolute top-3 left-3 right-3 flex items-center justify-between">
                        <span className="text-[10px] bg-amber-500/90 text-white font-bold px-2.5 py-1 rounded-full uppercase tracking-wider shadow-xs">
                          {t.sampleBadge}
                        </span>
                        {artist.is_verified && (
                          <span className="text-[10px] bg-emerald-600 text-white font-bold px-2.5 py-1 rounded-full flex items-center gap-1 shadow-xs">
                            <CheckCircle2 className="w-3 h-3" />
                            {t.verifiedBadge}
                          </span>
                        )}
                      </div>

                      {/* Artist Avatar & Location */}
                      <div className="absolute bottom-3 left-4 right-4 flex items-end gap-3">
                        <img
                          src={artist.avatar_url}
                          alt={artist.business_name}
                          className="w-14 h-14 rounded-full border-2 border-white object-cover shadow-md flex-shrink-0"
                        />
                        <div className="text-white">
                          <h3 className="font-bold text-base leading-tight burmese-title">
                            {artist.business_name}
                          </h3>
                          <div className="flex items-center gap-1.5 text-xs text-ivory-200 mt-0.5">
                            <MapPin className="w-3 h-3 text-gold-400" />
                            <span>
                              {artist.township_name_my}၊ {artist.region_name_my}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* Card Body */}
                    <div className="p-5 flex-1 flex flex-col justify-between">
                      <div>
                        {/* Rating, Experience, Travel Badge */}
                        <div className="flex items-center gap-2 mb-3 text-xs text-charcoal-700">
                          <div className="flex items-center gap-1 text-gold-600 font-bold bg-gold-50 px-2 py-0.5 rounded-md">
                            <Star className="w-3.5 h-3.5 fill-gold-500 text-gold-500" />
                            <span>{artist.rating_average.toFixed(2)}</span>
                          </div>
                          <span>•</span>
                          <span>
                            {artist.total_reviews} {t.reviewsCount}
                          </span>
                          <span>•</span>
                          <span>
                            {artist.experience_years} {t.experienceYears}
                          </span>
                        </div>

                        {/* Bio Excerpt */}
                        <p className="text-xs text-charcoal-700 line-clamp-2 leading-relaxed mb-4 burmese-body">
                          {locale === "my" ? artist.bio_my : artist.bio_en || artist.bio_my}
                        </p>

                        {/* Top Services */}
                        <div className="space-y-1.5 mb-4">
                          <span className="text-[11px] font-bold text-charcoal-600 uppercase tracking-wider block">
                            {locale === "my" ? "အဓိက ဝန်ဆောင်မှုများ" : "Primary Services"}
                          </span>
                          {artist.services.slice(0, 2).map((svc) => (
                            <div
                              key={svc.id}
                              className="flex items-center justify-between text-xs py-1 border-b border-ivory-200 last:border-none"
                            >
                              <span className="text-charcoal-800 font-medium truncate max-w-[200px]">
                                {locale === "my" ? svc.title_my : svc.title_en}
                              </span>
                              <span className="font-bold text-charcoal-900">
                                {formatMMK(svc.price_mmk)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Footer & Actions */}
                      <div className="pt-3 border-t border-ivory-200">
                        <div className="flex items-center justify-between mb-3">
                          <span className="text-xs text-charcoal-600">{t.startingPrice}</span>
                          <span className="text-sm font-extrabold text-gold-700">
                            {formatMMK(artist.starting_price_mmk)}
                          </span>
                        </div>

                        <div className="flex items-center gap-2">
                          <button
                            onClick={() => setViewingArtistDetail(artist)}
                            className="flex-1 py-2.5 rounded-xl border border-ivory-300 hover:bg-ivory-100 text-charcoal-800 font-bold text-xs transition-colors text-center"
                          >
                            {t.viewProfileBtn}
                          </button>
                          <button
                            onClick={() => handleOpenBookingModal(artist)}
                            className="flex-1 py-2.5 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold text-xs transition-colors shadow-xs text-center"
                          >
                            {t.requestBookingBtn}
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </main>
      )}

      {/* ==============================================================================
          3. ARTIST BUSINESS WORKSPACE VIEW
      ============================================================================== */}
      {currentRoleView === "artist" && (
        <main className="flex-1 bg-ivory-100 py-10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            {/* Header */}
            <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm mb-8 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-1.5 text-xs font-bold text-gold-700 bg-gold-100 px-3 py-1 rounded-full mb-2">
                  <Briefcase className="w-3.5 h-3.5" />
                  <span>{activeArtist.business_name} သီးသန့် လုပ်ငန်းခွင်</span>
                </div>
                <h1 className="text-2xl font-bold text-charcoal-900 burmese-title">
                  {t.artistWorkspaceTitle}
                </h1>
                <p className="text-xs text-charcoal-700 burmese-body">
                  {t.artistWorkspaceSubtitle}
                </p>
              </div>

              <div className="flex items-center gap-3">
                <button
                  onClick={() => setIsApplyingArtist(true)}
                  className="px-4 py-2 bg-charcoal-900 hover:bg-charcoal-800 text-white rounded-xl text-xs font-bold shadow-xs flex items-center gap-1.5"
                >
                  <PlusCircle className="w-4 h-4 text-gold-400" />
                  <span>{locale === "my" ? "ပညာရှင် အသစ် လျှောက်ထားရန်" : "New Artist Application"}</span>
                </button>
              </div>
            </div>

            {/* Verification Status Card */}
            <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-300 flex items-center justify-between mb-8">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center font-bold">
                  <CheckCircle2 className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-xs font-bold text-emerald-900 block">
                    လုပ်ငန်း အတည်ပြုချက် အခြေအနေ: {activeArtist.status}
                  </span>
                  <p className="text-[11px] text-emerald-800">
                    သင့်ပရိုဖိုင်ကို စီမံခန့်ခွဲသူမှ စိစစ်အတည်ပြုထားပြီးဖြစ်သဖြင့် အများပြည်သူရှာဖွေမှုတွင် တရားဝင် ဖော်ပြထားပါသည်။
                  </p>
                </div>
              </div>
              <span className="text-xs font-bold bg-emerald-200/80 text-emerald-900 px-3 py-1 rounded-full">
                Active in Directory
              </span>
            </div>

            {/* Social Media Links Manager (Phase 2 Requirement) */}
            <div className="bg-white rounded-2xl border border-ivory-300 shadow-sm p-6 mb-8">
              <div className="flex items-center justify-between pb-4 border-b border-ivory-200 mb-4">
                <div className="flex items-center gap-2">
                  <Globe className="w-5 h-5 text-gold-600" />
                  <div>
                    <h3 className="font-bold text-sm text-charcoal-900">{t.socialLinksTitle}</h3>
                    <p className="text-xs text-charcoal-600">
                      {locale === "my"
                        ? "Instagram, Facebook, TikTok စသော လူမှုကွန်ရက် လင့်ခ်များကို ထည့်သွင်းစီမံပါ (မစစ်ဆေးရသေးပါ အမှတ်အသားဖြင့် စတင်ပြသမည်)"
                        : "Manage validated profile URLs. Marked as Unverified until manually verified."}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => setIsAddingSocialLink(true)}
                  className="px-3.5 py-1.5 bg-gold-500 hover:bg-gold-600 text-white rounded-xl text-xs font-bold shadow-xs flex items-center gap-1.5"
                >
                  <PlusCircle className="w-4 h-4" />
                  <span>{t.addSocialBtn}</span>
                </button>
              </div>

              {/* Social Links List */}
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                {(activeArtist.social_links || []).map((link) => (
                  <div
                    key={link.id}
                    className="p-3 rounded-xl border border-ivory-300 bg-ivory-50 flex items-center justify-between"
                  >
                    <div className="flex items-center gap-2.5 overflow-hidden">
                      <div className="w-8 h-8 rounded-lg bg-gold-100 text-gold-700 flex items-center justify-center flex-shrink-0 font-bold text-xs">
                        {link.platform[0]}
                      </div>
                      <div className="overflow-hidden">
                        <span className="font-bold text-xs text-charcoal-900 block truncate">
                          {link.display_name}
                        </span>
                        <div className="flex items-center gap-1.5">
                          <span className="text-[10px] text-charcoal-600 truncate">{link.platform}</span>
                          <span className="text-[9px] bg-amber-100 text-amber-800 font-bold px-1.5 py-0.2 rounded">
                            {link.is_verified ? t.verifiedSocialBadge : t.unverifiedBadge}
                          </span>
                        </div>
                      </div>
                    </div>

                    <button
                      onClick={() => handleDeleteSocialLink(link.id)}
                      className="p-1.5 text-charcoal-600 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
                      title="Delete Link"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>

            {/* Portfolio Management Section (Phase 2 Requirement) */}
            <div className="bg-white rounded-2xl border border-ivory-300 shadow-sm p-6 mb-8">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-ivory-200 mb-4 gap-3">
                <div className="flex items-center gap-2">
                  <Camera className="w-5 h-5 text-gold-600" />
                  <div>
                    <h3 className="font-bold text-sm text-charcoal-900">{t.portfolioTitle}</h3>
                    <p className="text-xs text-charcoal-600">
                      {locale === "my"
                        ? "သတ်မှတ်ထားသော အမျိုးအစား (၁၀) မျိုးဖြင့် လက်ရာဓာတ်ပုံများ စုစည်းပြသပါ"
                        : "Organized across 10 standardized makeup categories"}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => setIsUploadingPhoto(true)}
                  className="px-3.5 py-1.5 bg-gold-500 hover:bg-gold-600 text-white rounded-xl text-xs font-bold shadow-xs flex items-center gap-1.5"
                >
                  <Upload className="w-4 h-4" />
                  <span>{t.uploadPhotoBtn}</span>
                </button>
              </div>

              {/* 10 Standardized Categories Filter */}
              <div className="flex items-center gap-1.5 overflow-x-auto pb-3 mb-4 scrollbar-none text-xs">
                <button
                  onClick={() => setSelectedPortfolioFilter("")}
                  className={`px-3 py-1.5 rounded-lg whitespace-nowrap font-bold transition-all ${
                    selectedPortfolioFilter === ""
                      ? "bg-gold-500 text-white shadow-xs"
                      : "bg-ivory-200 text-charcoal-700 hover:bg-ivory-300"
                  }`}
                >
                  {t.allCategories}
                </button>
                {CANONICAL_PORTFOLIO_CATEGORIES.map((cat) => (
                  <button
                    key={cat.id}
                    onClick={() => setSelectedPortfolioFilter(cat.id)}
                    className={`px-3 py-1.5 rounded-lg whitespace-nowrap font-bold transition-all ${
                      selectedPortfolioFilter === cat.id
                        ? "bg-gold-500 text-white shadow-xs"
                        : "bg-ivory-200 text-charcoal-700 hover:bg-ivory-300"
                    }`}
                  >
                    {locale === "my" ? cat.name_my : cat.name_en}
                  </button>
                ))}
              </div>

              {/* Portfolio Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                {(activeArtist.portfolio || [])
                  .filter((p) => !selectedPortfolioFilter || p.category_id === selectedPortfolioFilter)
                  .map((photo) => (
                    <div
                      key={photo.id}
                      className="rounded-xl border border-ivory-300 overflow-hidden bg-ivory-50 flex flex-col group"
                    >
                      <div className="relative h-40 bg-charcoal-800">
                        <img
                          src={photo.media_url}
                          alt={photo.caption_my}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                        />
                        {/* Privacy Status Badge */}
                        <div className="absolute top-2 left-2">
                          {photo.is_public ? (
                            <span className="text-[10px] bg-emerald-600 text-white font-bold px-2 py-0.5 rounded-md flex items-center gap-1 shadow-xs">
                              <Unlock className="w-2.5 h-2.5" />
                              {t.publicStatus}
                            </span>
                          ) : (
                            <span className="text-[10px] bg-amber-600 text-white font-bold px-2 py-0.5 rounded-md flex items-center gap-1 shadow-xs">
                              <Lock className="w-2.5 h-2.5" />
                              {t.privateStatus}
                            </span>
                          )}
                        </div>

                        {photo.is_client_photo && (
                          <div className="absolute bottom-2 left-2">
                            <span className="text-[9px] bg-black/75 text-ivory-200 px-2 py-0.5 rounded-md">
                              Client Photo: {photo.consent_status || "PENDING"}
                            </span>
                          </div>
                        )}
                      </div>

                      <div className="p-2.5">
                        <span className="text-[10px] uppercase font-bold text-gold-700 block">
                          {photo.category_id}
                        </span>
                        <p className="text-xs font-semibold text-charcoal-900 truncate">
                          {photo.caption_my}
                        </p>
                      </div>
                    </div>
                  ))}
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
                  <div
                    key={b.id}
                    className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 hover:bg-ivory-50/50 transition-colors"
                  >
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
                      <p className="text-xs font-semibold text-gold-700">
                        {b.service_title} — {formatMMK(b.total_amount_mmk)}
                      </p>
                      <p className="text-xs text-charcoal-600">
                        ရက်စွဲ: <strong>{b.appointment_date}</strong> ({b.start_time}) • နေရာ:{" "}
                        {b.venue_address}
                      </p>
                      {b.client_notes && (
                        <p className="text-xs text-charcoal-700 bg-ivory-100 p-2 rounded-lg mt-1 italic">
                          "{b.client_notes}"
                        </p>
                      )}
                    </div>

                    <div className="flex items-center gap-2">
                      {b.status === "REQUESTED" && (
                        <>
                          <button
                            onClick={() => handleArtistAction(b.id, "ACCEPT")}
                            className="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold shadow-xs"
                          >
                            {t.acceptBtn}
                          </button>
                          <button
                            onClick={() => handleArtistAction(b.id, "REJECT")}
                            className="px-3.5 py-2 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-300 rounded-xl text-xs font-bold"
                          >
                            {t.rejectBtn}
                          </button>
                        </>
                      )}

                      {b.status === "ACCEPTED" && (
                        <button
                          onClick={() => handleRecordManualPayment(b.id, b.total_amount_mmk)}
                          className="px-3.5 py-2 bg-gold-500 hover:bg-gold-600 text-white rounded-xl text-xs font-bold shadow-xs flex items-center gap-1.5"
                        >
                          <DollarSign className="w-3.5 h-3.5" />
                          <span>{t.recordPaymentBtn}</span>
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
          4. PLATFORM ADMIN PORTAL VIEW (PHASE 2 REVIEW QUEUE & AUDIT LOGS)
      ============================================================================== */}
      {currentRoleView === "admin" && (
        <main className="flex-1 bg-ivory-100 py-10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm mb-8">
              <h1 className="text-2xl font-bold text-charcoal-900 burmese-title">{t.adminTitle}</h1>
              <p className="text-xs text-charcoal-700 burmese-body">{t.adminSubtitle}</p>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <UserCheck className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm">{t.adminVerifications}</h3>
                </div>
                <p className="text-2xl font-extrabold text-charcoal-900 mb-1">
                  {applications.filter((a) => a.status === "PENDING_REVIEW").length} ဦး
                </p>
                <p className="text-xs text-charcoal-600">စိစစ်ဆဲ ပညာရှင် အသစ်များ</p>
              </div>

              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <ShieldAlert className="w-5 h-5 text-rose-600" />
                  <h3 className="font-bold text-sm">Privacy Consents Active</h3>
                </div>
                <p className="text-2xl font-extrabold text-charcoal-900 mb-1">
                  {clientConsents.length} တောင်းဆိုချက်
                </p>
                <p className="text-xs text-charcoal-600">Client Image Protection Enforced</p>
              </div>

              <div className="bg-white p-6 rounded-2xl border border-ivory-300 shadow-sm">
                <div className="flex items-center gap-2 mb-3">
                  <History className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm">Audit Trail Records</h3>
                </div>
                <p className="text-2xl font-extrabold text-charcoal-900 mb-1">
                  {auditLogs.length} မှတ်တမ်း
                </p>
                <p className="text-xs text-charcoal-600">Full Administrative Audit Trace</p>
              </div>
            </div>

            {/* Artist Application Review Queue */}
            <div className="bg-white rounded-2xl border border-ivory-300 shadow-sm overflow-hidden mb-8">
              <div className="p-5 border-b border-ivory-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <UserCheck className="w-5 h-5 text-gold-600" />
                  <div>
                    <h2 className="text-base font-bold text-charcoal-900">{t.adminAppReviewTitle}</h2>
                    <p className="text-xs text-charcoal-600">
                      စိစစ်အတည်ပြုပြီးမှသာ အများပြည်သူရှာဖွေမှုတွင် တရားဝင် ဖော်ပြပါမည်။
                    </p>
                  </div>
                </div>

                {/* Filter Tabs */}
                <div className="flex items-center gap-1 text-xs">
                  {["ALL", "PENDING_REVIEW", "NEEDS_MORE_INFORMATION", "APPROVED", "REJECTED"].map((st) => (
                    <button
                      key={st}
                      onClick={() => setAdminAppStatusFilter(st)}
                      className={`px-2.5 py-1 rounded-lg font-bold text-[11px] transition-all ${
                        adminAppStatusFilter === st
                          ? "bg-gold-500 text-white shadow-xs"
                          : "bg-ivory-100 text-charcoal-700 hover:bg-ivory-200"
                      }`}
                    >
                      {st}
                    </button>
                  ))}
                </div>
              </div>

              <div className="divide-y divide-ivory-200">
                {applications
                  .filter((a) => adminAppStatusFilter === "ALL" || a.status === adminAppStatusFilter)
                  .map((app) => (
                    <div key={app.id} className="p-5 flex flex-col md:flex-row md:items-start justify-between gap-4">
                      <div className="space-y-2">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-sm text-charcoal-900">{app.full_name}</span>
                          <span className="text-xs text-charcoal-600">({app.business_name})</span>
                          <span
                            className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full ${
                              app.status === "APPROVED"
                                ? "bg-emerald-100 text-emerald-800"
                                : app.status === "PENDING_REVIEW"
                                ? "bg-amber-100 text-amber-800"
                                : app.status === "NEEDS_MORE_INFORMATION"
                                ? "bg-blue-100 text-blue-800"
                                : "bg-rose-100 text-rose-800"
                            }`}
                          >
                            {app.status}
                          </span>
                        </div>

                        <div className="text-xs text-charcoal-700 space-y-1">
                          <p>
                            ဖုန်း: <strong>{app.phone_number}</strong> {app.email && `• အီးမေးလ်: ${app.email}`}
                          </p>
                          <p>
                            မြို့နယ်: <strong>{app.township_name_my}</strong> • အတွေ့အကြုံ:{" "}
                            <strong>{app.experience_years} နှစ်</strong>
                          </p>
                          <p className="bg-ivory-100 p-2 rounded-lg text-charcoal-800 italic">
                            "{app.bio_my}"
                          </p>
                          {app.admin_decision_notes && (
                            <p className="text-[11px] text-blue-800 bg-blue-50 p-2 rounded-lg">
                              Admin Notes: {app.admin_decision_notes}
                            </p>
                          )}
                        </div>

                        <div className="flex items-center gap-3 pt-1 text-xs">
                          <a
                            href={app.nrc_or_id_document_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-gold-700 hover:text-gold-800 font-bold underline"
                          >
                            <FileText className="w-3.5 h-3.5" />
                            <span>NRC / ID စာရွက်စာတမ်း စစ်ဆေးရန်</span>
                          </a>
                        </div>
                      </div>

                      {/* Admin Actions */}
                      <div className="flex flex-wrap md:flex-col gap-2">
                        {app.status !== "APPROVED" && (
                          <button
                            onClick={() => handleAdminAppAction(app.id, "APPROVE")}
                            className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold shadow-xs flex items-center justify-center gap-1"
                          >
                            <Check className="w-3.5 h-3.5" />
                            {t.approveAppBtn}
                          </button>
                        )}
                        {app.status !== "NEEDS_MORE_INFORMATION" && (
                          <button
                            onClick={() => handleAdminAppAction(app.id, "REQUEST_MORE_INFO")}
                            className="px-3 py-1.5 bg-blue-50 hover:bg-blue-100 text-blue-800 border border-blue-200 rounded-lg text-xs font-bold flex items-center justify-center gap-1"
                          >
                            <AlertCircle className="w-3.5 h-3.5" />
                            {t.requestInfoBtn}
                          </button>
                        )}
                        {app.status !== "REJECTED" && (
                          <button
                            onClick={() => handleAdminAppAction(app.id, "REJECT")}
                            className="px-3 py-1.5 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-300 rounded-lg text-xs font-bold flex items-center justify-center gap-1"
                          >
                            <Ban className="w-3.5 h-3.5" />
                            {t.rejectAppBtn}
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* Platform Audit Logs Table */}
            <div className="bg-white rounded-2xl border border-ivory-300 shadow-sm overflow-hidden">
              <div className="p-5 border-b border-ivory-200 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <History className="w-5 h-5 text-gold-600" />
                  <h3 className="font-bold text-sm text-charcoal-900">{t.auditLogsTitle}</h3>
                </div>
                <span className="text-xs text-charcoal-600">အပြည့်အစုံ မှတ်တမ်းတင်ထားသည်</span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-ivory-100 border-b border-ivory-200 font-bold text-charcoal-800">
                    <tr>
                      <th className="p-3">{t.timeColumn}</th>
                      <th className="p-3">{t.actionColumn}</th>
                      <th className="p-3">{t.actorColumn}</th>
                      <th className="p-3">{t.targetColumn}</th>
                      <th className="p-3">အသေးစိတ် (Details)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-ivory-200">
                    {auditLogs.map((log) => (
                      <tr key={log.id} className="hover:bg-ivory-50/50">
                        <td className="p-3 whitespace-nowrap text-charcoal-600 font-mono text-[11px]">
                          {log.created_at.slice(0, 19).replace("T", " ")}
                        </td>
                        <td className="p-3 font-bold text-charcoal-900">
                          <span className="bg-ivory-200 px-2 py-0.5 rounded text-[11px]">
                            {log.action}
                          </span>
                        </td>
                        <td className="p-3 text-charcoal-700">{log.actor_user_id}</td>
                        <td className="p-3 text-charcoal-600 font-mono text-[11px]">{log.target_id}</td>
                        <td className="p-3 text-charcoal-700 max-w-xs">{log.details}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </main>
      )}

      {/* ==============================================================================
          5. MODAL: FULL ARTIST PROFILE & PORTFOLIO VIEWER
      ============================================================================== */}
      {viewingArtistDetail && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-3xl w-full p-6 sm:p-8 shadow-2xl border border-ivory-300 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-ivory-200 pb-4 mb-5">
              <div>
                <h3 className="text-xl font-bold text-charcoal-900 burmese-title">
                  {viewingArtistDetail.business_name}
                </h3>
                <p className="text-xs text-charcoal-600 flex items-center gap-1.5 mt-0.5">
                  <MapPin className="w-3.5 h-3.5 text-gold-600" />
                  <span>
                    {viewingArtistDetail.township_name_my}၊ {viewingArtistDetail.region_name_my}
                  </span>
                </p>
              </div>
              <button
                onClick={() => setViewingArtistDetail(null)}
                className="w-8 h-8 rounded-full bg-ivory-200 flex items-center justify-center text-charcoal-700 hover:bg-ivory-300"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Social Media Links Display (With Unverified label) */}
            {(viewingArtistDetail.social_links || []).length > 0 && (
              <div className="mb-6">
                <span className="text-xs font-bold text-charcoal-700 block mb-2">
                  {t.socialLinksTitle}
                </span>
                <div className="flex flex-wrap gap-2">
                  {viewingArtistDetail.social_links.map((link) => (
                    <a
                      key={link.id}
                      href={link.url}
                      target="_blank"
                      rel="noreferrer"
                      className="px-3 py-1.5 rounded-xl border border-ivory-300 bg-ivory-50 hover:bg-ivory-100 text-xs flex items-center gap-2 font-medium"
                    >
                      <Globe className="w-3.5 h-3.5 text-gold-600" />
                      <span>{link.display_name}</span>
                      <span className="text-[9px] bg-amber-100 text-amber-800 font-bold px-1.5 py-0.5 rounded">
                        {link.is_verified ? t.verifiedSocialBadge : t.unverifiedBadge}
                      </span>
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* Public Portfolio Photos (Hard Rule: Only public & consented photos) */}
            <div>
              <span className="text-xs font-bold text-charcoal-700 block mb-3">
                {t.portfolioTitle} (အများပြည်သူကြည့်ရှုနိုင်သော မိတ်ကပ်လက်ရာများ)
              </span>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {viewingArtistDetail.portfolio
                  .filter((p) => !p.is_client_photo || p.is_public)
                  .map((photo) => (
                    <div
                      key={photo.id}
                      className="rounded-xl border border-ivory-300 overflow-hidden bg-ivory-50"
                    >
                      <img
                        src={photo.media_url}
                        alt={photo.caption_my}
                        className="w-full h-36 object-cover"
                      />
                      <div className="p-2">
                        <span className="text-[10px] uppercase font-bold text-gold-700 block">
                          {photo.category_id}
                        </span>
                        <p className="text-xs text-charcoal-900 truncate font-semibold">
                          {photo.caption_my}
                        </p>
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-ivory-200 flex justify-end gap-3">
              <button
                onClick={() => setViewingArtistDetail(null)}
                className="px-4 py-2 bg-ivory-200 text-charcoal-800 rounded-xl text-xs font-bold"
              >
                {t.cancelBtn}
              </button>
              <button
                onClick={() => {
                  const target = viewingArtistDetail;
                  setViewingArtistDetail(null);
                  handleOpenBookingModal(target);
                }}
                className="px-5 py-2 bg-gold-500 hover:bg-gold-600 text-white rounded-xl text-xs font-bold shadow-xs"
              >
                {t.requestBookingBtn}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ==============================================================================
          6. MODAL: APPLY AS NEW ARTIST
      ============================================================================== */}
      {isApplyingArtist && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl border border-ivory-300 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-ivory-200 pb-4 mb-5">
              <div>
                <h3 className="text-lg font-bold text-charcoal-900 burmese-title">
                  {locale === "my" ? "မိတ်ကပ်ပညာရှင် အသစ် လျှောက်ထားခြင်း" : "Artist Registration"}
                </h3>
                <p className="text-xs text-charcoal-600">
                  {locale === "my" ? "စိစစ်ပြီးပါက အများပြည်သူရှာဖွေမှုတွင် တရားဝင် ဖော်ပြပေးပါမည်" : "Awaiting admin review"}
                </p>
              </div>
              <button
                onClick={() => setIsApplyingArtist(false)}
                className="w-8 h-8 rounded-full bg-ivory-200 flex items-center justify-center text-charcoal-700 hover:bg-ivory-300"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {appSubmittedMsg ? (
              <div className="text-center py-8">
                <CheckCircle2 className="w-12 h-12 text-emerald-600 mx-auto mb-3" />
                <p className="text-sm font-bold text-charcoal-900">{appSubmittedMsg}</p>
              </div>
            ) : (
              <form onSubmit={handleSubmitApplication} className="space-y-3.5 text-xs">
                <div>
                  <label className="block font-bold text-charcoal-700 mb-1">အမည် အပြည့်အစုံ</label>
                  <input
                    type="text"
                    required
                    placeholder="ဥပမာ - သီရိမေ"
                    value={appFullName}
                    onChange={(e) => setAppFullName(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block font-bold text-charcoal-700 mb-1">ဖုန်းနံပါတ်</label>
                    <input
                      type="tel"
                      required
                      placeholder="09988776655"
                      value={appPhone}
                      onChange={(e) => setAppPhone(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                    />
                  </div>
                  <div>
                    <label className="block font-bold text-charcoal-700 mb-1">အီးမေးလ် (ရှိပါက)</label>
                    <input
                      type="email"
                      placeholder="thirimay@example.com"
                      value={appEmail}
                      onChange={(e) => setAppEmail(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                    />
                  </div>
                </div>

                <div>
                  <label className="block font-bold text-charcoal-700 mb-1">လုပ်ငန်း အမည်</label>
                  <input
                    type="text"
                    required
                    placeholder="Thiri May Glam & Glow"
                    value={appBusinessName}
                    onChange={(e) => setAppBusinessName(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block font-bold text-charcoal-700 mb-1">မြို့နယ် ရွေးချယ်ပါ</label>
                    <select
                      value={appTownshipPcode}
                      onChange={(e) => setAppTownshipPcode(e.target.value)}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                    >
                      {MYANMAR_LOCATIONS.map((loc) => (
                        <option key={loc.pcode} value={loc.pcode}>
                          {loc.name_my} ({loc.region_my})
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block font-bold text-charcoal-700 mb-1">အတွေ့အကြုံ (နှစ်)</label>
                    <input
                      type="number"
                      min={0}
                      max={50}
                      value={appExperienceYears}
                      onChange={(e) => setAppExperienceYears(Number(e.target.value))}
                      className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                    />
                  </div>
                </div>

                <div>
                  <label className="block font-bold text-charcoal-700 mb-1">ကိုယ်ရေးအကျဉ်း (Bio)</label>
                  <textarea
                    rows={2}
                    required
                    placeholder="စမ်းချောင်းမြို့နယ်တွင် စတူဒီယိုဖွင့်လှစ်ထားပြီး ခေတ်မီ မိတ်ကပ်များကို..."
                    value={appBioMy}
                    onChange={(e) => setAppBioMy(e.target.value)}
                    className="w-full p-2.5 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                  />
                </div>

                <div>
                  <label className="block font-bold text-charcoal-700 mb-1">
                    NRC မှတ်ပုံတင် သို့မဟုတ် အထောက်အထား URL
                  </label>
                  <input
                    type="url"
                    required
                    placeholder="https://storage.hlahlalay.internal/id-docs/nrc.jpg"
                    value={appNrcUrl}
                    onChange={(e) => setAppNrcUrl(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                  />
                </div>

                <div>
                  <label className="block font-bold text-charcoal-700 mb-1">
                    လက်ရာ နမူနာလင့်ခ်များ (Instagram / Portfolio URL)
                  </label>
                  <input
                    type="text"
                    placeholder="https://instagram.com/thirimay_glam"
                    value={appPortfolioUrls}
                    onChange={(e) => setAppPortfolioUrls(e.target.value)}
                    className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                  />
                </div>

                <div className="flex items-center gap-3 pt-3">
                  <button
                    type="button"
                    onClick={() => setIsApplyingArtist(false)}
                    className="flex-1 py-2.5 rounded-xl border border-ivory-300 text-charcoal-700 font-bold"
                  >
                    {t.cancelBtn}
                  </button>
                  <button
                    type="submit"
                    className="flex-1 py-2.5 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold shadow-md"
                  >
                    လျှောက်လွှာ တင်သွင်းမည်
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* ==============================================================================
          7. MODAL: ADD SOCIAL LINK (VALIDATED URL)
      ============================================================================== */}
      {isAddingSocialLink && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-ivory-300">
            <div className="flex items-center justify-between border-b border-ivory-200 pb-3 mb-4">
              <h3 className="text-base font-bold text-charcoal-900">{t.addSocialBtn}</h3>
              <button onClick={() => setIsAddingSocialLink(false)}>
                <X className="w-4 h-4 text-charcoal-600" />
              </button>
            </div>

            <form onSubmit={handleAddSocialLink} className="space-y-3 text-xs">
              <div>
                <label className="block font-bold text-charcoal-700 mb-1">Platform</label>
                <select
                  value={newSocialPlatform}
                  onChange={(e) => setNewSocialPlatform(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                >
                  <option value="INSTAGRAM">Instagram (https://instagram.com/username)</option>
                  <option value="FACEBOOK">Facebook (https://facebook.com/page)</option>
                  <option value="TIKTOK">TikTok (https://tiktok.com/@username)</option>
                  <option value="YOUTUBE">YouTube (https://youtube.com/@channel)</option>
                  <option value="WEBSITE">Website (https://yourstudio.com)</option>
                </select>
              </div>

              <div>
                <label className="block font-bold text-charcoal-700 mb-1">Profile URL</label>
                <input
                  type="url"
                  required
                  placeholder={`https://${newSocialPlatform.toLowerCase()}.com/your_handle`}
                  value={newSocialUrl}
                  onChange={(e) => setNewSocialUrl(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                />
                {socialUrlError && <p className="text-rose-600 text-[11px] mt-1">{socialUrlError}</p>}
              </div>

              <div>
                <label className="block font-bold text-charcoal-700 mb-1">Display Name (Optional)</label>
                <input
                  type="text"
                  placeholder="@your_handle"
                  value={newSocialDisplayName}
                  onChange={(e) => setNewSocialDisplayName(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                />
              </div>

              <div className="p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-[11px]">
                သတိပြုရန်: စနစ်စည်းမျဉ်းအရ အသစ်ထည့်သွင်းသော လင့်ခ်များသည် စိစစ်ပြီးသည့်တိုင်အောင် "မစစ်ဆေးရသေးပါ" အမှတ်အသားဖြင့်သာ ပေါ်မည်ဖြစ်ပါသည်။
              </div>

              <div className="flex gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setIsAddingSocialLink(false)}
                  className="flex-1 py-2.5 rounded-xl border border-ivory-300 text-charcoal-700 font-bold"
                >
                  {t.cancelBtn}
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2.5 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold shadow-xs"
                >
                  သိမ်းဆည်းမည်
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ==============================================================================
          8. MODAL: UPLOAD PORTFOLIO PHOTO (CLIENT CONSENT SYSTEM)
      ============================================================================== */}
      {isUploadingPhoto && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-ivory-300">
            <div className="flex items-center justify-between border-b border-ivory-200 pb-3 mb-4">
              <h3 className="text-base font-bold text-charcoal-900">{t.uploadPhotoBtn}</h3>
              <button onClick={() => setIsUploadingPhoto(false)}>
                <X className="w-4 h-4 text-charcoal-600" />
              </button>
            </div>

            <form onSubmit={handleUploadPhoto} className="space-y-3 text-xs">
              <div>
                <label className="block font-bold text-charcoal-700 mb-1">
                  မိတ်ကပ် အမျိုးအစား (၁၀ မျိုး)
                </label>
                <select
                  value={newPhotoCategory}
                  onChange={(e) => setNewPhotoCategory(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900 font-medium"
                >
                  {CANONICAL_PORTFOLIO_CATEGORIES.map((cat) => (
                    <option key={cat.id} value={cat.id}>
                      {cat.name_my} ({cat.name_en})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block font-bold text-charcoal-700 mb-1">ဓာတ်ပုံ URL</label>
                <input
                  type="url"
                  required
                  placeholder="https://images.unsplash.com/photo-..."
                  value={newPhotoUrl}
                  onChange={(e) => setNewPhotoUrl(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                />
              </div>

              <div>
                <label className="block font-bold text-charcoal-700 mb-1">ခေါင်းစဉ် / ရှင်းလင်းချက်</label>
                <input
                  type="text"
                  required
                  placeholder="သတို့သမီး မင်္ဂလာဦးနံနက်ခင်း အလှ"
                  value={newPhotoCaptionMy}
                  onChange={(e) => setNewPhotoCaptionMy(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                />
              </div>

              <div>
                <label className="block font-bold text-charcoal-700 mb-1">Service Tags</label>
                <input
                  type="text"
                  placeholder="Bridal, Radiant, Gold Glow"
                  value={newPhotoTags}
                  onChange={(e) => setNewPhotoTags(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-ivory-300 bg-ivory-50 text-charcoal-900"
                />
              </div>

              {/* MANDATORY CLIENT PHOTO CONSENT CHECKBOX */}
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200">
                <label className="flex items-start gap-2 cursor-pointer font-bold text-rose-900">
                  <input
                    type="checkbox"
                    checked={newPhotoIsClient}
                    onChange={(e) => setNewPhotoIsClient(e.target.checked)}
                    className="mt-0.5 accent-rose-600 rounded"
                  />
                  <span>{t.isClientPhotoLabel}</span>
                </label>
                <p className="text-[11px] text-rose-800 mt-1 leading-relaxed">
                  {t.clientConsentNotice}
                </p>
              </div>

              <div className="flex gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setIsUploadingPhoto(false)}
                  className="flex-1 py-2.5 rounded-xl border border-ivory-300 text-charcoal-700 font-bold"
                >
                  {t.cancelBtn}
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2.5 rounded-xl bg-gold-500 hover:bg-gold-600 text-white font-bold shadow-xs"
                >
                  တင်သွင်းမည်
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ==============================================================================
          9. MODAL: INTERACTIVE BOOKING REQUEST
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
                    <p className="font-bold text-charcoal-900">
                      ရက်ချိန်း မှတ်ပုံတင်အမှတ်: {lastSubmittedBooking.id}
                    </p>
                    <p>ဝန်ဆောင်မှု: {lastSubmittedBooking.service_title}</p>
                    <p>ကျသင့်ငွေ: {formatMMK(lastSubmittedBooking.total_amount_mmk)}</p>
                    <p>
                      ရက်စွဲ/အချိန်: {lastSubmittedBooking.appointment_date} (
                      {lastSubmittedBooking.start_time})
                    </p>
                    <p className="text-amber-700 font-semibold">
                      အခြေအနေ: {t.statusRequested}
                    </p>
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
              <form onSubmit={handleBookingSubmit} className="space-y-4 text-xs font-medium">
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
          10. FOOTER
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
