import 'package:flutter/material.dart';

/// Hla Hla Lay (လှလှလေး) Design System Palette
class AppColors {
  // Warm Ivory Canvas
  static const Color ivoryCanvas = Color(0xFFFAF7F2);
  static const Color ivorySurface = Color(0xFFFFFFFF);
  static const Color ivoryBorder = Color(0xFFEAE2D5);

  // Champagne Gold Accent
  static const Color goldPrimary = Color(0xFFD4AF37);
  static const Color goldDark = Color(0xFF9B7B38);
  static const Color goldLight = Color(0xFFF3DC9B);

  // Muted Rose Secondary
  static const Color roseMuted = Color(0xFFD98880);
  static const Color roseSoft = Color(0xFFF5D4D7);

  // Charcoal Typography
  static const Color charcoal900 = Color(0xFF1F2421);
  static const Color charcoal700 = Color(0xFF414743);
  static const Color charcoal500 = Color(0xFF717773);
}

class AppTheme {
  static ThemeData get lightTheme {
    return ThemeData(
      useMaterial3: true,
      scaffoldBackgroundColor: AppColors.ivoryCanvas,
      colorScheme: ColorScheme.light(
        primary: AppColors.goldPrimary,
        secondary: AppColors.roseMuted,
        surface: AppColors.ivorySurface,
        onPrimary: Colors.white,
        onSurface: AppColors.charcoal900,
      ),
      appBarTheme: const AppBarTheme(
        backgroundColor: Colors.white,
        foregroundColor: AppColors.charcoal900,
        elevation: 0,
        centerTitle: false,
      ),
      cardTheme: CardThemeData(
        color: AppColors.ivorySurface,
        elevation: 1,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: AppColors.ivoryBorder, width: 1),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: AppColors.goldPrimary,
          foregroundColor: Colors.white,
          elevation: 1,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        ),
      ),
    );
  }
}
