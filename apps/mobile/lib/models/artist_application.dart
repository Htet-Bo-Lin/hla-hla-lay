// Artist Registration Application Model
// Represents a makeup artist's application to join the platform.
// Status transitions: DRAFT → PENDING_REVIEW → APPROVED / REJECTED / NEEDS_MORE_INFORMATION / SUSPENDED

/// Application status constants matching backend enum values.
class ApplicationStatus {
  static const String draft = 'DRAFT';
  static const String pendingReview = 'PENDING_REVIEW';
  static const String needsMoreInformation = 'NEEDS_MORE_INFORMATION';
  static const String approved = 'APPROVED';
  static const String rejected = 'REJECTED';
  static const String suspended = 'SUSPENDED';
}

/// An artist's registration application submitted to the platform.
///
/// **Sample data notice**: Any application loaded from local sample data
/// is for demonstration purposes only. It does not represent a real artist
/// or verified professional.
class ArtistApplication {
  final String id;
  final String artistId;
  final String userId;
  final String status;

  // Personal information
  final String fullName;
  final String phoneNumber;
  final String? email;
  final String? profilePhotoUrl;

  // Location
  final String? regionPcode;
  final String? regionNameMy;
  final String? townshipPcode;
  final String? townshipNameMy;

  // Professional information
  final int? experienceYears;
  final String? bioMy;
  final String? bioEn;

  // Verification
  final String? nrcOrIdDocumentUrl;

  // Admin review
  final String? adminNotes;
  final String? reviewedBy;

  // Timestamps
  final DateTime submittedAt;
  final DateTime? reviewedAt;
  final DateTime createdAt;

  /// Whether this record is sample/demonstration data.
  final bool isSample;

  const ArtistApplication({
    required this.id,
    required this.artistId,
    required this.userId,
    required this.status,
    required this.fullName,
    required this.phoneNumber,
    this.email,
    this.profilePhotoUrl,
    this.regionPcode,
    this.regionNameMy,
    this.townshipPcode,
    this.townshipNameMy,
    this.experienceYears,
    this.bioMy,
    this.bioEn,
    this.nrcOrIdDocumentUrl,
    this.adminNotes,
    this.reviewedBy,
    required this.submittedAt,
    this.reviewedAt,
    required this.createdAt,
    this.isSample = false,
  });

  /// Creates an [ArtistApplication] from a JSON map (e.g. API response).
  factory ArtistApplication.fromJson(Map<String, dynamic> json) {
    return ArtistApplication(
      id: json['id'] as String,
      artistId: json['artist_id'] as String,
      userId: json['user_id'] as String,
      status: json['status'] as String,
      fullName: json['full_name'] as String,
      phoneNumber: json['phone_number'] as String,
      email: json['email'] as String?,
      profilePhotoUrl: json['profile_photo_url'] as String?,
      regionPcode: json['region_pcode'] as String?,
      regionNameMy: json['region_name_my'] as String?,
      townshipPcode: json['township_pcode'] as String?,
      townshipNameMy: json['township_name_my'] as String?,
      experienceYears: json['experience_years'] as int?,
      bioMy: json['bio_my'] as String?,
      bioEn: json['bio_en'] as String?,
      nrcOrIdDocumentUrl: json['nrc_or_id_document_url'] as String?,
      adminNotes: json['admin_notes'] as String?,
      reviewedBy: json['reviewed_by'] as String?,
      submittedAt: DateTime.parse(json['submitted_at'] as String),
      reviewedAt: json['reviewed_at'] != null
          ? DateTime.parse(json['reviewed_at'] as String)
          : null,
      createdAt: DateTime.parse(json['created_at'] as String),
      isSample: json['is_sample'] as bool? ?? false,
    );
  }

  /// Converts this application to a JSON map for API requests.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'artist_id': artistId,
      'user_id': userId,
      'status': status,
      'full_name': fullName,
      'phone_number': phoneNumber,
      if (email != null) 'email': email,
      if (profilePhotoUrl != null) 'profile_photo_url': profilePhotoUrl,
      if (regionPcode != null) 'region_pcode': regionPcode,
      if (regionNameMy != null) 'region_name_my': regionNameMy,
      if (townshipPcode != null) 'township_pcode': townshipPcode,
      if (townshipNameMy != null) 'township_name_my': townshipNameMy,
      if (experienceYears != null) 'experience_years': experienceYears,
      if (bioMy != null) 'bio_my': bioMy,
      if (bioEn != null) 'bio_en': bioEn,
      if (nrcOrIdDocumentUrl != null)
        'nrc_or_id_document_url': nrcOrIdDocumentUrl,
      if (adminNotes != null) 'admin_notes': adminNotes,
      if (reviewedBy != null) 'reviewed_by': reviewedBy,
      'submitted_at': submittedAt.toIso8601String(),
      if (reviewedAt != null) 'reviewed_at': reviewedAt!.toIso8601String(),
      'created_at': createdAt.toIso8601String(),
      'is_sample': isSample,
    };
  }

  /// Returns true if this application is awaiting admin review.
  bool get isPending => status == ApplicationStatus.pendingReview;

  /// Returns true if the artist is approved and can appear in public search.
  bool get isApproved => status == ApplicationStatus.approved;

  /// Returns a localised status label in Burmese (default) or English.
  String statusLabelMy() {
    switch (status) {
      case ApplicationStatus.draft:
        return 'မူကြမ်း';
      case ApplicationStatus.pendingReview:
        return 'စစ်ဆေးဆဲ';
      case ApplicationStatus.needsMoreInformation:
        return 'အချက်အလက်ထပ်လိုအပ်သည်';
      case ApplicationStatus.approved:
        return 'အတည်ပြုပြီး';
      case ApplicationStatus.rejected:
        return 'ငြင်းပယ်ခံရ';
      case ApplicationStatus.suspended:
        return 'ဆိုင်းငံ့ထား';
      default:
        return status;
    }
  }

  @override
  String toString() =>
      'ArtistApplication(id: $id, status: $status, fullName: $fullName)';
}
