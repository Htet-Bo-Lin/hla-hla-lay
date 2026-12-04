// Social Media Link Model
// Represents a makeup artist's external social media or portfolio URL.
// Links are never auto-verified — is_verified is always false on creation.

/// Supported social media platforms.
class SocialPlatform {
  static const String instagram = 'instagram';
  static const String facebook = 'facebook';
  static const String tiktok = 'tiktok';
  static const String youtube = 'youtube';
  static const String website = 'website';
  static const String other = 'other';

  static const List<String> all = [
    instagram,
    facebook,
    tiktok,
    youtube,
    website,
    other,
  ];
}

/// An artist's social media or portfolio link.
///
/// **Verification policy**: [isVerified] is always `false` at creation.
/// Platform administrators may manually verify links in the future.
/// Never display a link as verified unless [isVerified] is explicitly `true`.
class SocialLink {
  final String id;
  final String artistId;

  /// One of the [SocialPlatform] constant values.
  final String platform;

  /// The validated external URL.
  final String url;

  /// Optional display name shown instead of the raw URL.
  final String? displayName;

  /// Whether the link has been manually verified by a platform administrator.
  /// **Always `false` at creation.** Do not auto-set this to `true`.
  final bool isVerified;

  /// Display order among the artist's links (lower = first).
  final int sortOrder;

  final DateTime createdAt;
  final DateTime updatedAt;

  const SocialLink({
    required this.id,
    required this.artistId,
    required this.platform,
    required this.url,
    this.displayName,
    required this.isVerified,
    required this.sortOrder,
    required this.createdAt,
    required this.updatedAt,
  });

  /// Creates a [SocialLink] from a JSON map (e.g. API response).
  factory SocialLink.fromJson(Map<String, dynamic> json) {
    return SocialLink(
      id: json['id'] as String,
      artistId: json['artist_id'] as String,
      platform: json['platform'] as String,
      url: json['url'] as String,
      displayName: json['display_name'] as String?,
      isVerified: json['is_verified'] as bool? ?? false,
      sortOrder: json['sort_order'] as int? ?? 0,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }

  /// Converts this link to a JSON map for API requests.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'artist_id': artistId,
      'platform': platform,
      'url': url,
      if (displayName != null) 'display_name': displayName,
      'is_verified': isVerified,
      'sort_order': sortOrder,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
    };
  }

  /// Returns the platform display name in Burmese.
  String get platformLabelMy {
    switch (platform) {
      case SocialPlatform.instagram:
        return 'အင်စတာဂရမ်';
      case SocialPlatform.facebook:
        return 'ဖေ့စ်ဘွတ်';
      case SocialPlatform.tiktok:
        return 'တစ်တော့';
      case SocialPlatform.youtube:
        return 'ယူတျူး';
      case SocialPlatform.website:
        return 'ဝဘ်ဆိုဒ်';
      default:
        return 'အခြား';
    }
  }

  /// Returns the display label: [displayName] if set, otherwise the [url].
  String get label => displayName != null && displayName!.isNotEmpty
      ? displayName!
      : url;

  @override
  String toString() =>
      'SocialLink(id: $id, platform: $platform, url: $url, isVerified: $isVerified)';
}
