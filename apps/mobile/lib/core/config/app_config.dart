/// Public client-side runtime configuration injected via `--dart-define`.
///
/// SECURITY RULE: NEVER place SUPABASE_SERVICE_ROLE_KEY, GEMINI_API_KEY,
/// OPENAI_API_KEY, or USDA_FDC_API_KEY inside Flutter source code.
abstract final class AppConfig {
  static const String apiBaseUrl = String.fromEnvironment(
    'MOBILE_API_BASE_URL',
    defaultValue: 'https://calolens-v6.vercel.app/api/v1',
  );

  static const String supabaseUrl = String.fromEnvironment(
    'MOBILE_SUPABASE_URL',
    defaultValue: '',
  );

  static const String supabaseAnonKey = String.fromEnvironment(
    'MOBILE_SUPABASE_ANON_KEY',
    defaultValue: '',
  );
}
