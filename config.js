/* Supabase connection settings.
 *
 * Both values below are safe to ship in client-side code. The publishable key
 * is designed to be public; access is controlled by Row Level Security policies
 * on the database (see supabase/schema.sql), not by keeping this key secret.
 *
 * NEVER put a `sb_secret_...` service-role key in this file. It bypasses RLS
 * entirely, and anything in this file is visible to every visitor.
 */
window.CODEDRILL_CONFIG = {
  SUPABASE_URL: 'https://uwqwkawxdtokfeoobwtl.supabase.co',

  SUPABASE_PUBLISHABLE_KEY: 'sb_publishable_biy8omRRj0PnUGps-t83vA_uOHUl_cc',

  // Sign-in uses real email addresses. Set this to true if you ever want to
  // allow bare usernames too — they get stored as `<username>@<USERNAME_DOMAIN>`,
  // since Supabase password auth is always keyed on an email.
  ALLOW_USERNAME_LOGIN: false,
  USERNAME_DOMAIN: 'codexapp.dev',
};
