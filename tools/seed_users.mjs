#!/usr/bin/env node
/* Bulk-create test users in Supabase.
 *
 *   node tools/seed_users.mjs 25              # create 25 users
 *   node tools/seed_users.mjs 10 --prefix qa  # qa001, qa002, …
 *   node tools/seed_users.mjs 5 --check       # don't create anything, just probe
 *
 * Credentials are written to tools/test-users.csv so you can sign in as any of
 * them later. Uses only the publishable key — the same public signup endpoint
 * the app itself uses — so no service-role key is involved.
 *
 * Requires "Confirm email" to be OFF in Supabase, otherwise every account is
 * created but stuck unconfirmed. The script checks this first and stops.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.dirname(HERE);

// Read config.js without executing it as a module.
const cfgSrc = fs.readFileSync(path.join(ROOT, 'config.js'), 'utf8');
const pick = (key) => (cfgSrc.match(new RegExp(`${key}:\\s*'([^']+)'`)) || [])[1];
const URL_ = pick('SUPABASE_URL');
const KEY = pick('SUPABASE_PUBLISHABLE_KEY');
const DOMAIN = pick('USERNAME_DOMAIN') || 'example.com';

if (!URL_ || !KEY) {
  console.error('Could not read SUPABASE_URL / SUPABASE_PUBLISHABLE_KEY from config.js');
  process.exit(1);
}

const args = process.argv.slice(2);
const count = Number(args.find((a) => /^\d+$/.test(a)) || 10);
const pIdx = args.indexOf('--prefix');
const prefix = (pIdx >= 0 ? (args[pIdx + 1] || 'test') : 'test').replace(/[^a-z0-9]/gi, '');
const checkOnly = args.includes('--check');

// Supabase rejects RFC-2606 reserved domains (example.com, *.test, *.local …),
// so the usable domain has to be discovered rather than assumed.
const CANDIDATE_DOMAINS = [DOMAIN, 'codexapp.dev', 'codexpractice.app',
                           'apcodex.dev', 'qa-codex.com'];

const ALPHABET = 'abcdefghjkmnpqrstuvwxyz23456789';
const randomPassword = (groups = 3, size = 4) =>
  Array.from({ length: groups }, () =>
    Array.from({ length: size }, () =>
      ALPHABET[crypto.randomInt(ALPHABET.length)]).join('')).join('-');

// A service-role key, if supplied via the environment, lets us create users
// that are already confirmed — no email sent, no dashboard toggle needed.
// It is read from the environment and never written to disk, because it
// bypasses Row Level Security and must never reach the browser.
const SECRET = process.env.SUPABASE_SECRET_KEY || '';
const ADMIN = SECRET.startsWith('sb_secret_') || SECRET.startsWith('eyJ');

async function signUp(email, password, username) {
  if (ADMIN) {
    const res = await fetch(`${URL_}/auth/v1/admin/users`, {
      method: 'POST',
      headers: {
        apikey: SECRET,
        Authorization: `Bearer ${SECRET}`,
        'Content-Type': 'application/json',
      },
      // email_confirm marks the address confirmed at creation time.
      body: JSON.stringify({
        email, password, email_confirm: true, user_metadata: { username },
      }),
    });
    const body = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, body, admin: true };
  }
  const res = await fetch(`${URL_}/auth/v1/signup`, {
    method: 'POST',
    headers: { apikey: KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, data: { username } }),
  });
  const body = await res.json().catch(() => ({}));
  return { ok: res.ok, status: res.status, body };
}

const CONFIRM_HELP = `
  Supabase → Authentication → Sign In / Providers → Email
  → turn OFF "Confirm email" → Save`;

function diagnose(status, body) {
  const msg = body.msg || body.error_description || body.message || `HTTP ${status}`;
  if (/over_email_send_rate_limit|email rate limit/i.test(msg + body.error_code)) {
    return { fatal: true, why: 'rate', text: `
Supabase is still trying to SEND confirmation emails, and its built-in mail
service is rate-limited (a few per hour on the free tier).

That means "Confirm email" is still ON. Turn it off:
${CONFIRM_HELP}

With confirmation off no email is sent at all, so the rate limit stops
applying entirely and you can create users as fast as you like.` };
  }
  if (/signups? not allowed|disabled/i.test(msg)) {
    return { fatal: true, why: 'signups', text: `
Email signups are disabled for this project. Enable them:
  Supabase → Authentication → Sign In / Providers → Email → Enable` };
  }
  if (/invalid/i.test(msg)) return { fatal: false, why: 'domain', text: msg };
  return { fatal: true, why: 'other', text: msg };
}

/** Find a domain this project's GoTrue will accept, and confirm signups work. */
async function preflight() {
  const tried = [];
  for (const domain of [...new Set(CANDIDATE_DOMAINS)]) {
    const user = `${prefix}probe${Date.now().toString(36).slice(-5)}`;
    const r = await signUp(`${user}@${domain}`, randomPassword(), user);

    if (r.ok) {
      const live = r.admin || !!(r.body.access_token || r.body.session ||
                      r.body.user?.email_confirmed_at || r.body.email_confirmed_at);
      if (!live) {
        console.error(`
Email confirmation is still ON, so new accounts cannot sign in.

Either turn it off:
${CONFIRM_HELP}

…or leave it on and seed with a service-role key, which creates users
already confirmed without changing any project setting:

  SUPABASE_SECRET_KEY='sb_secret_…' node tools/seed_users.mjs ${count}

(Get it from Project Settings → API Keys → Secret keys. Keep it in the
environment only — never in config.js, which ships to the browser.)

(A probe account "${user}" was created unconfirmed — delete it under
Authentication → Users if you like.)`);
        process.exit(1);
      }
      return { domain, probe: user };
    }

    const d = diagnose(r.status, r.body);
    if (d.fatal) { console.error(d.text); process.exit(1); }
    tried.push(`${domain} — ${d.text}`);
    await new Promise((res) => setTimeout(res, 300));
  }

  console.error(`\nNo usable email domain found. Tried:\n  ${tried.join('\n  ')}\n\n` +
    `Set USERNAME_DOMAIN in config.js to a domain your project accepts.`);
  process.exit(1);
}

if (ADMIN) console.log('Using the admin API — users are created pre-confirmed.');
const { domain: DOMAIN_OK, probe: probeUser } = await preflight();
if (!ADMIN) console.log('Email confirmation is off — accounts are usable immediately.');
console.log(`Using domain: ${DOMAIN_OK}`);

if (DOMAIN_OK !== DOMAIN) {
  const updated = cfgSrc.replace(/(USERNAME_DOMAIN:\s*')[^']+(')/, `$1${DOMAIN_OK}$2`);
  fs.writeFileSync(path.join(ROOT, 'config.js'), updated);
  console.log(`Updated USERNAME_DOMAIN in config.js (was "${DOMAIN}")`);
}

if (checkOnly) {
  console.log(`Probe account created: ${probeUser}. Nothing else was created.`);
  process.exit(0);
}

// --- create the batch ----------------------------------------------------
console.log(`\nCreating ${count} users at ${URL_} …\n`);
const made = [];
const failed = [];

for (let i = 1; i <= count; i++) {
  const username = `${prefix}${String(i).padStart(3, '0')}`;
  const password = randomPassword();
  const r = await signUp(`${username}@${DOMAIN_OK}`, password, username);
  if (r.ok) {
    made.push({ username, password });
    process.stdout.write(`  ✓ ${username}  ${password}\n`);
  } else {
    const msg = r.body.msg || r.body.error_description || `HTTP ${r.status}`;
    failed.push({ username, msg });
    process.stdout.write(`  ✕ ${username}  ${msg}\n`);
  }
  // Supabase rate-limits signups per IP; a small gap keeps the batch clean.
  await new Promise((res) => setTimeout(res, 350));
}

if (made.length) {
  const csvPath = path.join(HERE, 'test-users.csv');
  const existing = fs.existsSync(csvPath);
  const rows = made.map((u) => `${u.username},${u.password},${u.username}@${DOMAIN_OK}`);
  fs.appendFileSync(csvPath,
    (existing ? '' : 'username,password,email\n') + rows.join('\n') + '\n');
  console.log(`\nWrote ${made.length} credentials to tools/test-users.csv`);
}

console.log(`\n${made.length} created, ${failed.length} failed.`);
if (failed.length) {
  const rate = failed.filter((f) => /rate|too many/i.test(f.msg)).length;
  if (rate) console.log(`${rate} hit Supabase's signup rate limit — rerun later to top up.`);
}
console.log(`Sign in at http://localhost:8731 with any username above.`);
