// Portfolio Photo Model
// Represents a single photograph in a makeup artist's portfolio gallery.
// Client photos are PRIVATE by default and require explicit client consent before public display.

/// Canonical makeup portfolio categories.
class PortfolioCategory {
  final String id;
  final String nameMy;
  final String nameEn;
  final String? descriptionMy;
  final int sortOrder;

  const PortfolioCategory({
    required this.id,
    required this.nameMy,
    required this.nameEn,
    this.descriptionMy,
    required this.sortOrder,
  });

  factory PortfolioCategory.fromJson(Map<String, dynamic> json) {
    return PortfolioCategory(
      id: json['id'] as String,
      nameMy: json['name_my'] as String,
      nameEn: json['name_en'] as String,
      descriptionMy: json['description_my'] as String?,
      sortOrder: json['sort_order'] as int? ?? 0,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'name_my': nameMy,
        'name_en': nameEn,
        if (descriptionMy != null) 'description_my': descriptionMy,
        'sort_order': sortOrder,
      };
}

/// Pre-defined canonical portfolio categories matching backend seed data.
const List<PortfolioCategory> kPortfolioCategories = [
  PortfolioCategory(
    id: 'bridal',
    nameMy: 'မင်္ဂလာပွဲမိတ်ကပ်',
    nameEn: 'Bridal Makeup',
    sortOrder: 1,
  ),
  PortfolioCategory(
    id: 'pre_wedding',
    nameMy: 'လက်ထပ်ခင်းမိတ်ကပ်',
    nameEn: 'Pre-Wedding Makeup',
    sortOrder: 2,
  ),
  PortfolioCategory(
    id: 'engagement',
    nameMy: 'လက်စွပ်တပ်ပွဲမိတ်ကပ်',
    nameEn: 'Engagement Makeup',
    sortOrder: 3,
  ),
  PortfolioCategory(
    id: 'party',
    nameMy: 'ပါတီမိတ်ကပ်',
    nameEn: 'Party Makeup',
    sortOrder: 4,
  ),
  PortfolioCategory(
    id: 'natural',
    nameMy: 'သဘာဝကျသောမိတ်ကပ်',
    nameEn: 'Natural Makeup',
    sortOrder: 5,
  ),
  PortfolioCategory(
    id: 'soft_glam',
    nameMy: 'ပြေပြစ်သောဂလမ်မိတ်ကပ်',
    nameEn: 'Soft Glam',
    sortOrder: 6,
  ),
  PortfolioCategory(
    id: 'traditional',
    nameMy: 'ရိုးရာမိတ်ကပ်',
    nameEn: 'Traditional Makeup',
    sortOrder: 7,
  ),
  PortfolioCategory(
    id: 'editorial',
    nameMy: 'အနုပညာမိတ်ကပ်',
    nameEn: 'Editorial Makeup',
    sortOrder: 8,
  ),
  PortfolioCategory(
    id: 'graduation',
    nameMy: 'ဘွဲ့ရပွဲမိတ်ကပ်',
    nameEn: 'Graduation Makeup',
    sortOrder: 9,
  ),
  PortfolioCategory(
    id: 'other',
    nameMy: 'အခြား',
    nameEn: 'Other',
    sortOrder: 10,
  ),
];

/// Consent status values for client photos in a portfolio.
class ConsentStatus {
  static const String pending = 'PENDING';
  static const String approved = 'APPROVED';
  static const String rejected = 'REJECTED';
  static const String revoked = 'REVOKED';
}

/// A single photograph in an artist's portfolio.
///
/// **Privacy rules**:
/// - If [isClientPhoto] is `true`, the photo is private by default
///   ([isPublic] = `false`, [consentStatus] = `PENDING`).
/// - A photo with [isClientPhoto] = `true` must not be displayed publicly
///   unless [consentStatus] = `APPROVED` AND [isPublic] = `true`.
/// - Consent revocation ([consentStatus] = `REVOKED`) must immediately
///   set [isPublic] back to `false`.
///
/// **Sample data notice**: Photos loaded from local sample data are for
/// demonstration purposes only and do not represent real client photographs.
class PortfolioPhoto {
  final String id;
  final String artistId;
  final String? categoryId;
  final String? galleryId;

  /// The URL of the photograph (private storage URL for client photos).
  final String mediaUrl;

  /// Caption in Burmese.
  final String? captionMy;

  /// Caption in English.
  final String? captionEn;

  /// Service tags associated with this photograph.
  final List<String> serviceTags;

  /// Whether this is a client's photograph (requires consent).
  final bool isClientPhoto;

  /// Whether this photo is publicly visible.
  /// Must be `false` if [isClientPhoto] = `true` and consent is not `APPROVED`.
  final bool isPublic;

  /// Consent status for client photos (see [ConsentStatus]).
  /// Only meaningful when [isClientPhoto] = `true`.
  final String? consentStatus;

  /// Whether this record is sample/demonstration data.
  final bool isSample;

  /// Sample notice displayed to users (Burmese).
  final String? sampleNoticeMy;

  final DateTime createdAt;
  final DateTime updatedAt;

  const PortfolioPhoto({
    required this.id,
    required this.artistId,
    this.categoryId,
    this.galleryId,
    required this.mediaUrl,
    this.captionMy,
    this.captionEn,
    this.serviceTags = const [],
    required this.isClientPhoto,
    required this.isPublic,
    this.consentStatus,
    this.isSample = false,
    this.sampleNoticeMy,
    required this.createdAt,
    required this.updatedAt,
  });

  /// Creates a [PortfolioPhoto] from a JSON map (e.g. API response).
  factory PortfolioPhoto.fromJson(Map<String, dynamic> json) {
    return PortfolioPhoto(
      id: json['id'] as String,
      artistId: json['artist_id'] as String,
      categoryId: json['category_id'] as String?,
      galleryId: json['gallery_id'] as String?,
      mediaUrl: json['media_url'] as String,
      captionMy: json['caption_my'] as String?,
      captionEn: json['caption_en'] as String?,
      serviceTags: (json['service_tags'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      isClientPhoto: json['is_client_photo'] as bool? ?? false,
      isPublic: json['is_public'] as bool? ?? false,
      consentStatus: json['consent_status'] as String?,
      isSample: json['is_sample'] as bool? ?? false,
      sampleNoticeMy: json['sample_notice_my'] as String?,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }

  /// Converts this photo to a JSON map for API requests.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'artist_id': artistId,
      if (categoryId != null) 'category_id': categoryId,
      if (galleryId != null) 'gallery_id': galleryId,
      'media_url': mediaUrl,
      if (captionMy != null) 'caption_my': captionMy,
      if (captionEn != null) 'caption_en': captionEn,
      'service_tags': serviceTags,
      'is_client_photo': isClientPhoto,
      'is_public': isPublic,
      if (consentStatus != null) 'consent_status': consentStatus,
      'is_sample': isSample,
      if (sampleNoticeMy != null) 'sample_notice_my': sampleNoticeMy,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
    };
  }

  /// Returns true if this photo may be shown publicly.
  bool get canBeDisplayedPublicly {
    if (!isPublic) return false;
    if (isClientPhoto && consentStatus != ConsentStatus.approved) return false;
    return true;
  }

  @override
  String toString() =>
      'PortfolioPhoto(id: $id, isClientPhoto: $isClientPhoto, '
      'isPublic: $isPublic, consentStatus: $consentStatus)';
}
