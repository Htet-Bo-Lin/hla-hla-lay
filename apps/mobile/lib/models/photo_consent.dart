// Photo Consent Model
// Represents a client's consent decision for a portfolio photograph.
//
// SECURITY CONTRACT:
// - Only the client (identified by their authenticated user ID) may approve
//   or reject a consent request.
// - An artist must NEVER be able to approve consent on behalf of a client.
// - Consent revocation must immediately remove public access to the photograph,
//   including any cached or publicly accessible URLs.

/// Photo consent status values.
class PhotoConsentStatus {
  static const String pending = 'PENDING';
  static const String approved = 'APPROVED';
  static const String rejected = 'REJECTED';
  static const String revoked = 'REVOKED';
}

/// A consent record linking a client to a portfolio photograph.
///
/// **Security rules enforced by the backend**:
/// 1. Only the client identified by [clientId] may act on this consent.
/// 2. Artists cannot approve consent on behalf of clients.
/// 3. When status becomes [PhotoConsentStatus.revoked], the linked photo's
///    `is_public` field is immediately set to `false`.
class PhotoConsent {
  final String id;
  final String photoId;

  /// The URL of the photograph being reviewed for consent.
  final String photoUrl;

  final String artistId;
  final String artistName;

  /// The authenticated client user ID who must action this consent.
  final String clientId;
  final String clientName;

  /// Current consent status (see [PhotoConsentStatus]).
  final String status;

  /// Optional message from the client when rejecting or revoking.
  final String? clientNote;

  final DateTime requestedAt;
  final DateTime? respondedAt;
  final DateTime? revokedAt;

  const PhotoConsent({
    required this.id,
    required this.photoId,
    required this.photoUrl,
    required this.artistId,
    required this.artistName,
    required this.clientId,
    required this.clientName,
    required this.status,
    this.clientNote,
    required this.requestedAt,
    this.respondedAt,
    this.revokedAt,
  });

  /// Creates a [PhotoConsent] from a JSON map (e.g. API response).
  factory PhotoConsent.fromJson(Map<String, dynamic> json) {
    return PhotoConsent(
      id: json['id'] as String,
      photoId: json['photo_id'] as String,
      photoUrl: json['photo_url'] as String,
      artistId: json['artist_id'] as String,
      artistName: json['artist_name'] as String,
      clientId: json['client_id'] as String,
      clientName: json['client_name'] as String,
      status: json['status'] as String,
      clientNote: json['client_note'] as String?,
      requestedAt: DateTime.parse(json['requested_at'] as String),
      respondedAt: json['responded_at'] != null
          ? DateTime.parse(json['responded_at'] as String)
          : null,
      revokedAt: json['revoked_at'] != null
          ? DateTime.parse(json['revoked_at'] as String)
          : null,
    );
  }

  /// Converts this consent record to a JSON map for API requests.
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'photo_id': photoId,
      'photo_url': photoUrl,
      'artist_id': artistId,
      'artist_name': artistName,
      'client_id': clientId,
      'client_name': clientName,
      'status': status,
      if (clientNote != null) 'client_note': clientNote,
      'requested_at': requestedAt.toIso8601String(),
      if (respondedAt != null)
        'responded_at': respondedAt!.toIso8601String(),
      if (revokedAt != null) 'revoked_at': revokedAt!.toIso8601String(),
    };
  }

  /// Returns true if the client has not yet acted on this consent request.
  bool get isPending => status == PhotoConsentStatus.pending;

  /// Returns true if the client has approved consent.
  bool get isApproved => status == PhotoConsentStatus.approved;

  /// Returns true if the client has revoked a previously granted consent.
  bool get isRevoked => status == PhotoConsentStatus.revoked;

  /// Returns a localised status label in Burmese.
  String get statusLabelMy {
    switch (status) {
      case PhotoConsentStatus.pending:
        return 'ဆုံးဖြတ်ချက်မပေးရသေး';
      case PhotoConsentStatus.approved:
        return 'ခွင့်ပြုပြီး';
      case PhotoConsentStatus.rejected:
        return 'ငြင်းပယ်ပြီး';
      case PhotoConsentStatus.revoked:
        return 'ရုပ်သိမ်းပြီး';
      default:
        return status;
    }
  }

  @override
  String toString() =>
      'PhotoConsent(id: $id, photoId: $photoId, clientId: $clientId, '
      'status: $status)';
}
