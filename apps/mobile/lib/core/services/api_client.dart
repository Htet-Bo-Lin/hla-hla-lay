import 'dart:convert';
import 'dart:io';

/// Lightweight HTTP API client for Hla Hla Lay (လှလှလေး) FastAPI backend.
/// Uses `dart:io` HttpClient so no additional third-party dependencies are required.
class HlaApiClient {
  final String baseUrl;
  final HttpClient _httpClient;

  HlaApiClient({
    this.baseUrl = const String.fromEnvironment(
      'HLA_API_BASE_URL',
      defaultValue: 'http://localhost:8000/api/v1',
    ),
    HttpClient? httpClient,
  }) : _httpClient = httpClient ?? HttpClient();

  Future<dynamic> _request(
    String method,
    String path, {
    Map<String, dynamic>? body,
    String? bearerToken,
  }) async {
    final uri = Uri.parse('$baseUrl$path');
    final request = await _httpClient.openUrl(method, uri);
    request.headers.set(HttpHeaders.contentTypeHeader, 'application/json; charset=utf-8');
    if (bearerToken != null && bearerToken.isNotEmpty) {
      request.headers.set(HttpHeaders.authorizationHeader, 'Bearer $bearerToken');
    }
    if (body != null) {
      request.add(utf8.encode(jsonEncode(body)));
    }

    final response = await request.close();
    final responseBody = await utf8.decoder.bind(response).join();
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw HttpException(
        'API error ${response.statusCode}: $responseBody',
        uri: uri,
      );
    }
    if (responseBody.isEmpty) return null;
    return jsonDecode(responseBody);
  }

  Future<Map<String, dynamic>> getHealth() async {
    return Map<String, dynamic>.from(await _request('GET', '/health') as Map);
  }

  Future<List<dynamic>> searchArtists({
    String? townshipPcode,
    String? categoryId,
    String? query,
  }) async {
    final params = <String, String>{};
    if (townshipPcode != null && townshipPcode.isNotEmpty) {
      params['township_pcode'] = townshipPcode;
    }
    if (categoryId != null && categoryId.isNotEmpty) {
      params['category_id'] = categoryId;
    }
    if (query != null && query.isNotEmpty) {
      params['query'] = query;
    }
    final qs = params.isEmpty ? '' : '?${Uri(queryParameters: params).query}';
    return List<dynamic>.from(await _request('GET', '/artists$qs') as List);
  }

  Future<List<dynamic>> listPortfolioCategories() async {
    return List<dynamic>.from(await _request('GET', '/portfolio/categories') as List);
  }

  Future<List<dynamic>> listClientConsents(String bearerToken, {String? statusFilter}) async {
    final qs = statusFilter != null ? '?status_filter=${Uri.encodeQueryComponent(statusFilter)}' : '';
    return List<dynamic>.from(
      await _request('GET', '/client/consents$qs', bearerToken: bearerToken) as List,
    );
  }

  Future<Map<String, dynamic>> actOnPhotoConsent({
    required String consentId,
    required String action,
    required String bearerToken,
    String? revocationReason,
  }) async {
    final res = await _request(
      'POST',
      '/client/consents/$consentId/action',
      bearerToken: bearerToken,
      body: {
        'action': action,
        if (revocationReason != null) 'revocation_reason': revocationReason,
      },
    );
    return Map<String, dynamic>.from(res as Map);
  }

  Future<Map<String, dynamic>> getPhotoAccessUrl({
    required String artistId,
    required String photoId,
    String? bearerToken,
  }) async {
    final res = await _request(
      'GET',
      '/artists/$artistId/portfolio/$photoId/access-url',
      bearerToken: bearerToken,
    );
    return Map<String, dynamic>.from(res as Map);
  }

  void close() {
    _httpClient.close();
  }
}
