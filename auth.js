/* =========================================================================
   Auth gate + progress sync.

   Owns the login screen, the Supabase session, and pulling/pushing progress.
   The app itself (app.js) is only started once a session exists.
   ========================================================================= */
'use strict';

let sb = null;
let currentUser = null;
let appStarted = false;

const cfg = window.CODEDRILL_CONFIG || {};
const CONFIGURED = /^https:\/\/[a-z0-9-]+\.supabase\.co\/?$/i.test(cfg.SUPABASE_URL || '');

/* ------------------------------------------------------------------ view */

const authEl = () => document.getElementById('auth');

function showAuth(html) {
  const el = authEl();
  el.innerHTML = `<div class="auth-card">
    <div class="auth-brand"><div class="brand-mark"></div><strong>CodeDrill</strong></div>
    ${html}
  </div>`;
  el.hidden = false;
  document.getElementById('shell').hidden = true;
  document.getElementById('boot').hidden = true;
}

function authError(msg) {
  const el = document.getElementById('authMsg');
  if (el) { el.textContent = msg; el.hidden = false; }
}

function setBusy(busy, label) {
  const btn = document.getElementById('authSubmit');
  if (!btn) return;
  btn.disabled = busy;
  btn.textContent = busy ? 'Working…' : label;
}

/** Friendlier wording than Supabase's raw error strings. */
function humanize(err) {
  const m = (err && err.message) || String(err);
  if (/Invalid login credentials/i.test(m)) return 'That email and password do not match an account.';
  if (/Email not confirmed/i.test(m)) return 'Check your inbox and confirm your email address first.';
  if (/User already registered/i.test(m)) return 'An account with that email already exists — sign in instead.';
  if (/Password should be at least/i.test(m)) return 'Password must be at least 6 characters.';
  if (/rate limit|too many/i.test(m)) return 'Too many attempts. Wait a minute and try again.';
  if (/Failed to fetch|NetworkError/i.test(m)) return 'Could not reach Supabase. Check your project URL and internet connection.';
  return m;
}

const USERNAME_MODE = cfg.ALLOW_USERNAME_LOGIN !== false;
const USERNAME_DOMAIN = cfg.USERNAME_DOMAIN || 'example.com';
const USERNAME_RE = /^[a-z0-9_.-]{3,24}$/i;

/** Supabase keys password auth on an email, so bare usernames get a synthetic one. */
function emailFor(identifier) {
  const id = identifier.trim();
  return id.includes('@') ? id.toLowerCase() : `${id.toLowerCase()}@${USERNAME_DOMAIN}`;
}

/** Show the username again rather than the synthetic address we stored. */
function displayName(user) {
  const meta = (user && user.user_metadata) || {};
  if (meta.username) return meta.username;
  const email = (user && user.email) || '';
  return email.endsWith('@' + USERNAME_DOMAIN) ? email.split('@')[0] : email;
}

/** Readable, unambiguous random password — no l/1/O/0 to mistype. */
function randomPassword(groups = 3, size = 4) {
  const alphabet = 'abcdefghjkmnpqrstuvwxyz23456789';
  const bytes = new Uint32Array(groups * size);
  crypto.getRandomValues(bytes);
  const chars = [...bytes].map((n) => alphabet[n % alphabet.length]);
  return Array.from({ length: groups }, (_, i) =>
    chars.slice(i * size, (i + 1) * size).join('')).join('-');
}

const FORM = (mode) => {
  const signup = mode === 'signup';
  const label = USERNAME_MODE ? 'Username' : 'Email';
  const placeholder = USERNAME_MODE
    ? (signup ? 'pick a username' : 'username') : 'you@school.edu';
  return `
    <h1>${signup ? 'Create your account' : 'Sign in'}</h1>
    <p class="auth-sub">${signup
      ? 'Your progress syncs across every device you sign in on.'
      : 'Welcome back.'}</p>
    <form id="authForm" novalidate>
      <label class="field">
        <span>${label}</span>
        <input id="authEmail" type="${USERNAME_MODE ? 'text' : 'email'}" required
               autocapitalize="none" spellcheck="false"
               autocomplete="${USERNAME_MODE ? 'username' : 'email'}"
               placeholder="${placeholder}">
      </label>
      <label class="field">
        <span>Password${signup ? '<button type="button" class="link-btn field-action" id="genPass">generate one</button>' : ''}</span>
        <input id="authPassword" type="${signup ? 'text' : 'password'}" required minlength="6"
               autocapitalize="none" spellcheck="false"
               autocomplete="${signup ? 'new-password' : 'current-password'}"
               placeholder="${signup ? 'At least 6 characters' : ''}">
      </label>
      <p class="auth-msg" id="authMsg" hidden></p>
      <button class="primary-btn auth-submit" id="authSubmit" type="submit">
        ${signup ? 'Create account' : 'Sign in'}
      </button>
    </form>
    <p class="auth-switch">
      ${signup ? 'Already have an account?' : 'New here?'}
      <button class="link-btn" id="authSwitch">${signup ? 'Sign in' : 'Create one'}</button>
    </p>`;
};

function renderAuth(mode = 'signin') {
  showAuth(FORM(mode));
  const label = mode === 'signup' ? 'Create account' : 'Sign in';

  document.getElementById('authSwitch').onclick = () =>
    renderAuth(mode === 'signup' ? 'signin' : 'signup');

  const gen = document.getElementById('genPass');
  if (gen) gen.onclick = () => {
    const field = document.getElementById('authPassword');
    field.value = randomPassword();
    field.focus();
  };

  document.getElementById('authForm').onsubmit = async (e) => {
    e.preventDefault();
    const identifier = document.getElementById('authEmail').value.trim();
    const password = document.getElementById('authPassword').value;
    const what = USERNAME_MODE ? 'username' : 'email';
    if (!identifier || !password) return authError(`Enter an ${what} and password.`);
    if (USERNAME_MODE && !identifier.includes('@') && !USERNAME_RE.test(identifier))
      return authError('Usernames are 3–24 characters: letters, numbers, . _ or -');
    if (!USERNAME_MODE && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(identifier))
      return authError('Enter a valid email address.');
    if (mode === 'signup' && password.length < 6)
      return authError('Password must be at least 6 characters.');

    const email = emailFor(identifier);
    const username = identifier.includes('@') ? identifier.split('@')[0] : identifier;

    setBusy(true, label);
    document.getElementById('authMsg').hidden = true;
    try {
      if (mode === 'signup') {
        const { data, error } = await sb.auth.signUp({
          email, password,
          // The confirmation link brings the user back to this page, signed in.
          options: { data: { username }, emailRedirectTo: appUrl() },
        });
        if (error) throw error;
        // No session means email confirmation is still switched on.
        if (!data.session) return confirmationScreen(email);
      } else {
        const { error } = await sb.auth.signInWithPassword({ email, password });
        if (error) throw error;
      }
      // onAuthStateChange takes it from here.
    } catch (err) {
      authError(humanize(err));
      setBusy(false, label);
    }
  };
}

const esc = (s) => String(s).replace(/[<>&"]/g, (c) =>
  ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));

/** This page's address without any hash or query, for auth email links. */
const appUrl = () => location.origin + location.pathname;

function confirmationScreen(email) {
  const synthetic = email.endsWith('@' + USERNAME_DOMAIN);
  showAuth(`
    <h1>${synthetic ? 'This address cannot be verified' : 'Check your email'}</h1>
    ${synthetic ? `
      <p class="auth-sub">New accounts must confirm their email, but
      <code>${esc(email)}</code> is a throwaway address that cannot receive
      mail. Sign up with a real email address instead.</p>`
    : `<p class="auth-sub">We sent a confirmation link to
       <strong>${esc(email)}</strong>. Click it to finish creating your
       account — you'll be signed in automatically.</p>
       <p class="auth-sub">Nothing arrived? Check spam, or
       <button class="link-btn" id="resendConfirm">send it again</button>.</p>
       <p class="auth-msg" id="authMsg" hidden></p>`}
    <button class="primary-btn auth-submit" id="backToSignIn">Back to sign in</button>`);
  document.getElementById('backToSignIn').onclick = () => renderAuth('signin');

  const resend = document.getElementById('resendConfirm');
  if (resend) resend.onclick = async () => {
    resend.disabled = true;
    const { error } = await sb.auth.resend({
      type: 'signup', email, options: { emailRedirectTo: appUrl() },
    });
    authError(error ? humanize(error) : 'Sent. It can take a minute to arrive.');
    resend.disabled = false;
  };
}

function configScreen() {
  showAuth(`
    <h1>Finish the Supabase setup</h1>
    <p class="auth-sub">Accounts need a project URL before they can work.</p>
    <ol class="auth-steps">
      <li>Open <code>config.js</code> in the project folder.</li>
      <li>Replace <code>YOUR-PROJECT-REF</code> with your real project URL from
          Supabase → Project Settings → API.</li>
      <li>Run <code>supabase/schema.sql</code> in the Supabase SQL Editor.</li>
      <li>Reload this page.</li>
    </ol>`);
}

/* ------------------------------------------------------------------ sync */

/** Merge a remote progress snapshot into the local one, keeping the larger counts. */
function mergeRemote(remote) {
  const local = progress;
  for (const [id, r] of Object.entries(remote.attempts)) {
    const l = local.attempts[id];
    local.attempts[id] = l
      ? { correct: Math.max(l.correct, r.correct), wrong: Math.max(l.wrong, r.wrong),
          last: Math.max(l.last || 0, r.last || 0) }
      : r;
  }
  local.streak = Math.max(local.streak || 0, remote.streak || 0);
  local.best = Math.max(local.best || 0, remote.best || 0);
  // Remote exam history is authoritative; local entries not yet pushed are kept.
  const seen = new Set(remote.exams.map((e) => e.at));
  local.exams = [...remote.exams, ...local.exams.filter((e) => !seen.has(e.at))]
    .sort((a, b) => b.at - a.at)
    .slice(0, 12);
  saveProgress();
}

async function syncPull() {
  const uid = currentUser.id;
  const [att, st, ex] = await Promise.all([
    sb.from('attempts').select('problem_id,correct_count,wrong_count,last_at').eq('user_id', uid),
    sb.from('user_stats').select('streak,best_streak,theme').eq('user_id', uid).maybeSingle(),
    sb.from('exam_results').select('taken_at,correct,total,pct,topics')
      .eq('user_id', uid).order('taken_at', { ascending: false }).limit(12),
  ]);
  if (att.error) throw att.error;
  if (st.error) throw st.error;
  if (ex.error) throw ex.error;

  const attempts = {};
  for (const r of att.data || []) {
    attempts[r.problem_id] = {
      correct: r.correct_count, wrong: r.wrong_count,
      last: r.last_at ? Date.parse(r.last_at) : 0,
    };
  }
  mergeRemote({
    attempts,
    streak: st.data ? st.data.streak : 0,
    best: st.data ? st.data.best_streak : 0,
    exams: (ex.data || []).map((e) => ({
      at: Date.parse(e.taken_at), right: e.correct, total: e.total,
      pct: e.pct, topics: e.topics || [],
    })),
  });
  if (st.data && st.data.theme) applyTheme(st.data.theme);
}

/** Push everything we hold. Used on first login to seed a fresh account. */
async function syncPushAll() {
  const uid = currentUser.id;
  const rows = Object.entries(progress.attempts).map(([problem_id, a]) => ({
    user_id: uid, problem_id,
    correct_count: a.correct, wrong_count: a.wrong,
    last_at: new Date(a.last || Date.now()).toISOString(),
  }));
  if (rows.length) {
    // Chunked: a single request with thousands of rows can exceed limits.
    for (let i = 0; i < rows.length; i += 500) {
      const { error } = await sb.from('attempts').upsert(rows.slice(i, i + 500));
      if (error) throw error;
    }
  }
  await pushStats();
}

async function pushAttempt(problemId) {
  if (!currentUser) return;
  const a = progress.attempts[problemId];
  const { error } = await sb.from('attempts').upsert({
    user_id: currentUser.id, problem_id: problemId,
    correct_count: a.correct, wrong_count: a.wrong,
    last_at: new Date(a.last || Date.now()).toISOString(),
  });
  if (error) console.warn('attempt sync failed', error.message);
}

async function pushStats() {
  if (!currentUser) return;
  const { error } = await sb.from('user_stats').upsert({
    user_id: currentUser.id,
    streak: progress.streak, best_streak: progress.best,
    theme: document.documentElement.dataset.theme || 'dark',
    updated_at: new Date().toISOString(),
  });
  if (error) console.warn('stats sync failed', error.message);
}

async function pushExam(result) {
  if (!currentUser) return;
  const { error } = await sb.from('exam_results').insert({
    user_id: currentUser.id,
    taken_at: new Date(result.at).toISOString(),
    correct: result.right, total: result.total, pct: result.pct,
    topics: result.topics,
  });
  if (error) console.warn('exam sync failed', error.message);
}

async function clearRemoteProgress() {
  if (!currentUser) return;
  const uid = currentUser.id;
  await Promise.all([
    sb.from('attempts').delete().eq('user_id', uid),
    sb.from('exam_results').delete().eq('user_id', uid),
  ]);
  await pushStats();
}

// app.js calls these; they are no-ops until a session exists.
window.codedrillSync = { pushAttempt, pushStats, pushExam, clearRemoteProgress };

/* --------------------------------------------------------------- session */

function renderAccountPill() {
  const el = document.getElementById('accountPill');
  if (!el || !currentUser) return;
  el.hidden = false;
  el.querySelector('.account-email').textContent = displayName(currentUser);
  el.querySelector('#signOutBtn').onclick = async () => {
    await sb.auth.signOut();
    location.reload();
  };
}

async function onSignedIn(user) {
  // A different account signed in (e.g. from another tab): start over clean
  // rather than let the previous account's progress leak into this one.
  if (appStarted && currentUser && currentUser.id !== user.id) return location.reload();
  currentUser = user;
  if (appStarted) return;
  appStarted = true;

  document.getElementById('auth').hidden = true;
  document.getElementById('boot').hidden = false;

  // Load only this account's cache. Anything in it not yet on the server
  // (answered while offline) is pushed back up to the same account.
  useProgressFor(user.id);
  const hadLocal = Object.keys(progress.attempts).length > 0;
  try {
    await syncPull();
    if (hadLocal) await syncPushAll();
  } catch (err) {
    console.warn('progress sync failed, continuing offline:', err.message);
    toastLater('Could not sync progress — working offline.');
  }

  await startApp();
  renderAccountPill();
}

let pendingToast = null;
function toastLater(msg) { pendingToast = msg; }
window.codedrillFlushToast = () => {
  if (pendingToast) { toast(pendingToast); pendingToast = null; }
};

async function boot() {
  if (!CONFIGURED) return configScreen();
  if (!window.supabase || !window.supabase.createClient) {
    return showAuth(`<h1>Could not load Supabase</h1>
      <p class="auth-sub">The Supabase client script failed to load. Check your
      internet connection and reload.</p>`);
  }

  sb = window.supabase.createClient(cfg.SUPABASE_URL, cfg.SUPABASE_PUBLISHABLE_KEY);
  window.sb = sb;

  sb.auth.onAuthStateChange((event, session) => {
    if (session && session.user) onSignedIn(session.user);
    else if (event === 'SIGNED_OUT') location.reload();
  });

  const { data } = await sb.auth.getSession();
  if (data.session) onSignedIn(data.session.user);
  else renderAuth('signin');
}

boot();
