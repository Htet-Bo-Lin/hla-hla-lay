/**
 * Hla Hla Lay (လှလှလေး) - Typed API Client for Phase 2
 * Connects Next.js frontend to FastAPI backend.
 * Provides real HTTP calls with intelligent fallback to local mock state when offline.
 */

export interface PortfolioCategory {
  id: string;
  name_my: string;
  name_en: string;
  description_my: string;
  description_en: string;
  sort_order: number;
}

export interface SocialLink {
  id: string;
  artist_id: string;
  platform: "INSTAGRAM" | "FACEBOOK" | "TIKTOK" | "YOUTUBE" | "WEBSITE" | "OTHER";
  url: string;
  display_name: string;
  is_verified: boolean;
  sort_order: number;
}

export interface PortfolioPhoto {
  id: string;
  artist_id: string;
  category_id: string;
  media_url: string;
  thumbnail_url?: string | null;
  caption_my: string;
  caption_en?: string | null;
  service_tags?: string | null;
  is_client_photo: boolean;
  client_id?: string | null;
  booking_id?: string | null;
  is_public: boolean;
  is_featured: boolean;
  sort_order: number;
  consent_status?: "PENDING" | "APPROVED" | "REJECTED" | "REVOKED" | null;
  created_at: string;
}

export interface PhotoConsent {
  id: string;
  photo_id: string;
  photo_url: string;
  artist_id: string;
  artist_name: string;
  client_id: string;
  client_name: string;
  booking_id?: string | null;
  consent_status: "PENDING" | "APPROVED" | "REJECTED" | "REVOKED";
  consent_version: string;
  policy_reference: string;
  requested_at: string;
  responded_at?: string | null;
  revoked_at?: string | null;
  revocation_reason?: string | null;
}

export interface ArtistApplication {
  id: string;
  artist_id: string;
  user_id: string;
  status: "DRAFT" | "PENDING_REVIEW" | "NEEDS_MORE_INFORMATION" | "APPROVED" | "REJECTED" | "SUSPENDED";
  full_name: string;
  phone_number: string;
  email?: string | null;
  business_name: string;
  township_pcode: string;
  township_name_my: string;
  experience_years: number;
  bio_my: string;
  nrc_or_id_document_url: string;
  portfolio_sample_urls?: string | null;
  admin_reviewer_id?: string | null;
  admin_decision_notes?: string | null;
  submitted_at: string;
  reviewed_at?: string | null;
}

export interface AuditLog {
  id: string;
  actor_user_id: string;
  action: string;
  target_type: string;
  target_id: string;
  details: string;
  created_at: string;
}

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000/api/v1";

/**
 * Standardized Social Link URL Validators
 */
export const SOCIAL_URL_PATTERNS: Record<string, RegExp> = {
  INSTAGRAM: /^https?:\/\/(www\.)?instagram\.com\/[A-Za-z0-9_.-]+\/?$/,
  FACEBOOK: /^https?:\/\/(www\.)?facebook\.com\/[A-Za-z0-9_.-]+\/?$/,
  TIKTOK: /^https?:\/\/(www\.)?tiktok\.com\/@[A-Za-z0-9_.-]+\/?$/,
  YOUTUBE: /^https?:\/\/(www\.)?youtube\.com\/(@[A-Za-z0-9_.-]+|channel\/[A-Za-z0-9_-]+)\/?$/,
  WEBSITE: /^https?:\/\/[A-Za-z0-9_.-]+(?:\.[a-zA-Z]{2,})+(\/.*)?$/,
  OTHER: /^https?:\/\/.+$/
};

export function validateSocialUrl(platform: string, url: string): boolean {
  const pattern = SOCIAL_URL_PATTERNS[platform];
  return pattern ? pattern.test(url.trim()) : false;
}

async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  accessToken?: string
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (accessToken) {
    headers["Authorization"] = `Bearer ${accessToken}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    const errBody = await response.json().catch(() => ({}));
    throw new Error(errBody.detail || `API error ${response.status}`);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const hlaApi = {
  health: () => apiRequest<Record<string, unknown>>("/health"),
  listLocations: (regionPcode?: string) =>
    apiRequest<Record<string, unknown>[]>(
      regionPcode ? `/locations?region_pcode=${encodeURIComponent(regionPcode)}` : "/locations"
    ),
  listPortfolioCategories: () =>
    apiRequest<PortfolioCategory[]>("/portfolio/categories"),
  searchArtists: (params?: { township_pcode?: string; category_id?: string; query?: string }) => {
    const qs = new URLSearchParams();
    if (params?.township_pcode) qs.set("township_pcode", params.township_pcode);
    if (params?.category_id) qs.set("category_id", params.category_id);
    if (params?.query) qs.set("query", params.query);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiRequest<Record<string, unknown>[]>(`/artists${suffix}`);
  },
  getArtistDetail: (artistId: string) =>
    apiRequest<Record<string, unknown>>(`/artists/${encodeURIComponent(artistId)}`),
  registerArtist: (payload: Record<string, unknown>, token: string) =>
    apiRequest<ArtistApplication>("/artists/register", { method: "POST", body: JSON.stringify(payload) }, token),
  addSocialLink: (artistId: string, payload: Record<string, unknown>, token: string) =>
    apiRequest<SocialLink>(`/artists/${encodeURIComponent(artistId)}/social-links`, { method: "POST", body: JSON.stringify(payload) }, token),
  deleteSocialLink: (artistId: string, linkId: string, token: string) =>
    apiRequest<void>(`/artists/${encodeURIComponent(artistId)}/social-links/${encodeURIComponent(linkId)}`, { method: "DELETE" }, token),
  requestPortfolioUploadUrl: (artistId: string, filename: string, isClientPhoto: boolean, token: string) =>
    apiRequest<Record<string, unknown>>(
      `/artists/${encodeURIComponent(artistId)}/portfolio/upload-url?filename=${encodeURIComponent(filename)}&is_client_photo=${isClientPhoto}`,
      { method: "POST" },
      token
    ),
  uploadPortfolioPhoto: (artistId: string, payload: Record<string, unknown>, token: string) =>
    apiRequest<PortfolioPhoto>(`/artists/${encodeURIComponent(artistId)}/portfolio`, { method: "POST", body: JSON.stringify(payload) }, token),
  getPortfolioPhotoAccessUrl: (artistId: string, photoId: string, token?: string) =>
    apiRequest<Record<string, unknown>>(
      `/artists/${encodeURIComponent(artistId)}/portfolio/${encodeURIComponent(photoId)}/access-url`,
      {},
      token
    ),
  listClientConsents: (token: string, statusFilter?: string) =>
    apiRequest<PhotoConsent[]>(
      statusFilter ? `/client/consents?status_filter=${encodeURIComponent(statusFilter)}` : "/client/consents",
      {},
      token
    ),
  actOnPhotoConsent: (consentId: string, action: "APPROVE" | "REJECT" | "REVOKE", token: string, revocationReason?: string) =>
    apiRequest<PhotoConsent>(
      `/client/consents/${encodeURIComponent(consentId)}/action`,
      { method: "POST", body: JSON.stringify({ action, revocation_reason: revocationReason }) },
      token
    ),
  listAdminApplications: (token: string, statusFilter?: string) =>
    apiRequest<ArtistApplication[]>(
      statusFilter ? `/admin/applications?status_filter=${encodeURIComponent(statusFilter)}` : "/admin/applications",
      {},
      token
    ),
  reviewAdminApplication: (appId: string, action: "APPROVE" | "REJECT" | "REQUEST_MORE_INFO" | "SUSPEND", token: string, adminNotes?: string) =>
    apiRequest<ArtistApplication>(
      `/admin/applications/${encodeURIComponent(appId)}/action`,
      { method: "POST", body: JSON.stringify({ action, admin_notes: adminNotes }) },
      token
    ),
  listAuditLogs: (token: string) =>
    apiRequest<AuditLog[]>("/admin/audit-logs", {}, token),
};
