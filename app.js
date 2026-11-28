/* =========================================================================
   CodeDrill — AP CS practice app
   Plain ES2020, no dependencies. State persists to localStorage.
   ========================================================================= */
'use strict';

// Progress is cached per account: `codex.progress.v1:<user id>`. The unscoped
// key is from before accounts were separated and is deleted on sight, since it
// can hold another account's progress.
const STORE_PREFIX = 'codex.progress.v1';
const LEGACY_STORE_KEY = STORE_PREFIX;
let storeKey = null;
const DIFFS = ['easy', 'medium', 'hard'];
const LETTERS = ['A', 'B', 'C', 'D'];

const $  = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

/* ------------------------------------------------------------------ state */

const state = {
  bank: null,
  byId: new Map(),
  view: 'dash',
  filters: { topics: new Set(), diffs: new Set(), types: new Set() },
  browse: { query: '', topics: new Set(), diffs: new Set(), limit: 40 },
  queue: [],
  qIndex: 0,
  picked: null,
  revealed: false,
  exam: null,
};

const blankProgress = () =>
  ({ attempts: {}, streak: 0, best: 0, lastDay: null, exams: [], theme: 'dark' });

// Starts empty; useProgressFor() fills it once we know who is signed in.
const progress = blankProgress();

/** Point progress at one account's cache, discarding whatever was loaded before. */
function useProgressFor(userId) {
  try { localStorage.removeItem(LEGACY_STORE_KEY); } catch { /* storage blocked */ }
  storeKey = `${STORE_PREFIX}:${userId}`;
  for (const k of Object.keys(progress)) delete progress[k];
  Object.assign(progress, blankProgress());
  try {
    const raw = localStorage.getItem(storeKey);
    if (raw) Object.assign(progress, JSON.parse(raw));
  } catch { /* corrupt or blocked — start blank */ }
}

function saveProgress() {
  if (!storeKey) return;  // nobody signed in: nothing to save against
  try { localStorage.setItem(storeKey, JSON.stringify(progress)); } catch { /* quota */ }
}

/* ------------------------------------------------------------ text utils */

const escapeHtml = (s) => String(s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** Minimal inline markdown: **bold**, `code`, and newlines. */
function richText(s) {
  return escapeHtml(s)
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}

const JAVA_KW = new Set(['abstract','assert','break','case','catch','class','const','continue',
  'default','do','else','enum','extends','final','finally','for','goto','if','implements',
  'import','instanceof','interface','native','new','package','private','protected','public',
  'return','static','strictfp','super','switch','synchronized','this','throw','throws',
  'transient','try','volatile','while','true','false','null']);
const JAVA_TYPE = new Set(['int','double','boolean','char','void','long','short','byte','float',
  'String','Integer','Double','Boolean','Character','List','ArrayList','Arrays','Math','System',
  'Object','Comparable','Iterable']);
const PY_KW = new Set(['and','as','assert','async','await','break','class','continue','def','del',
  'elif','else','except','finally','for','from','global','if','import','in','is','lambda',
  'None','nonlocal','not','or','pass','raise','return','True','False','try','while','with','yield']);
const PY_TYPE = new Set(['int','str','float','bool','list','dict','set','tuple','len','range',
  'print','sum','sorted','enumerate','zip','abs','max','min','any','all','copy']);

/**
 * Tokenizes source for display. Deliberately small: it handles strings,
 * comments, numbers, identifiers and nothing else, which is all the bank's
 * snippets need.
 */
function highlight(src, lang) {
  const kw = lang === 'python' ? PY_KW : JAVA_KW;
  const ty = lang === 'python' ? PY_TYPE : JAVA_TYPE;
  const lineComment = lang === 'python' ? '#' : '//';
  let out = '';
  let i = 0;

  const push = (cls, text) => { out += `<span class="tok-${cls}">${escapeHtml(text)}</span>`; };

  while (i < src.length) {
    const ch = src[i];

    // comments
    if (src.startsWith(lineComment, i)) {
      let j = src.indexOf('\n', i);
      if (j === -1) j = src.length;
      push('com', src.slice(i, j));
      i = j;
      continue;
    }
    // strings
    if (ch === '"' || ch === "'") {
      let j = i + 1;
      while (j < src.length && src[j] !== ch) {
        if (src[j] === '\\') j++;
        j++;
      }
      push('str', src.slice(i, Math.min(j + 1, src.length)));
      i = j + 1;
      continue;
    }
    // numbers
    if (/[0-9]/.test(ch) && !/[\w.]/.test(src[i - 1] || '')) {
      let j = i;
      while (j < src.length && /[0-9.]/.test(src[j])) j++;
      push('num', src.slice(i, j));
      i = j;
      continue;
    }
    // identifiers
    if (/[A-Za-z_]/.test(ch)) {
      let j = i;
      while (j < src.length && /[\w]/.test(src[j])) j++;
      const word = src.slice(i, j);
      if (kw.has(word)) push('kw', word);
      else if (ty.has(word)) push('type', word);
      else if (src[j] === '(') push('fn', word);
      else out += escapeHtml(word);
      i = j;
      continue;
    }
    out += escapeHtml(ch);
    i++;
  }
  return out;
}

/* ---------------------------------------------------------- progress api */

const attemptOf = (id) => progress.attempts[id];
const isSolved  = (id) => !!(attemptOf(id) && attemptOf(id).correct);
const isMissed  = (id) => !!(attemptOf(id) && attemptOf(id).wrong && !attemptOf(id).correct);

function recordAttempt(id, correct, countsForStreak = true) {
  const a = progress.attempts[id] || { correct: 0, wrong: 0 };
  if (correct) a.correct++; else a.wrong++;
  a.last = Date.now();
  progress.attempts[id] = a;

  if (countsForStreak) {
    progress.streak = correct ? progress.streak + 1 : 0;
    progress.best = Math.max(progress.best, progress.streak);
  }
  saveProgress();
  renderStreak();

  // Fire-and-forget: a failed sync must never block answering a question.
  if (window.codedrillSync) {
    window.codedrillSync.pushAttempt(id);
    if (countsForStreak) window.codedrillSync.pushStats();
  }
}

function stats(filterFn = null) {
  const pool = filterFn ? state.bank.problems.filter(filterFn) : state.bank.problems;
  let solved = 0, attempted = 0, right = 0, total = 0;
  for (const p of pool) {
    const a = attemptOf(p.id);
    if (!a) continue;
    attempted++;
    right += a.correct;
    total += a.correct + a.wrong;
    if (a.correct) solved++;
  }
  return {
    count: pool.length, solved, attempted, right, total,
    accuracy: total ? Math.round((right / total) * 100) : 0,
  };
}

/* ------------------------------------------------------------ components */

function difficultyTag(d) { return `<span class="tag ${d}">${d}</span>`; }

function codeBlock(p) {
  if (!p.code) return '';
  return `<pre class="code"><code>${highlight(p.code, p.lang || 'java')}</code></pre>`;
}

/** Choices that are long prose read better in the sans stack than in mono. */
function isProse(choices) {
  return choices.some((c) => c.length > 34 && /\s/.test(c) && !/[{};()[\]]/.test(c));
}

function questionCard(p, opts = {}) {
  const { picked, revealed, examMode } = opts;
  const prose = p.type === 'mcq' && isProse(p.choices);

  let body = '';
  if (p.type === 'mcq') {
    body = `<div class="choices">${p.choices.map((c, i) => {
      let cls = 'choice';
      if (prose) cls += ' prose';
      let mark = '';
      if (revealed) {
        if (i === p.answer) { cls += ' is-right'; mark = '✓'; }
        else if (i === picked) { cls += ' is-wrong'; mark = '✕'; }
      } else if (i === picked) {
        cls += ' is-picked';
      }
      return `<button class="${cls}" data-choice="${i}" ${revealed ? 'disabled' : ''}>
          <span class="choice-key">${LETTERS[i]}</span>
          <span class="choice-text">${escapeHtml(c)}</span>
          ${mark ? `<span class="choice-mark">${mark}</span>` : ''}
        </button>`;
    }).join('')}</div>`;
  } else {
    body = `<textarea class="frq-area" id="frqInput" spellcheck="false"
      placeholder="Write your ${p.lang === 'text' ? 'answer' : p.lang} here…">${escapeHtml(opts.draft || '')}</textarea>`;
  }

  let reveal = '';
  if (revealed) {
    if (p.type === 'mcq') {
      const right = picked === p.answer;
      reveal = `<div class="reveal ${right ? 'right' : 'wrong'}">
        <div class="reveal-head">${right ? '✓ Correct' : '✕ Not quite'}</div>
        <div class="reveal-body">${richText(p.explanation)}</div>
      </div>`;
    } else {
      reveal = `<div class="reveal">
        <div class="reveal-head">Model solution</div>
        <pre class="code">${highlight(p.solution, p.lang === 'text' ? 'python' : p.lang)}</pre>
        <div class="reveal-body">${richText(p.explanation)}</div>
      </div>`;
    }
  }

  const solvedTag = isSolved(p.id) ? '<span class="tag solved">solved</span>' : '';

  return `<article class="q-card">
    <div class="q-top">
      ${difficultyTag(p.difficulty)}
      <span class="tag">${escapeHtml(p.topic)}</span>
      ${p.type === 'frq' ? '<span class="tag type">free response</span>' : ''}
      ${examMode ? '' : solvedTag}
      <span class="q-id">${p.id}</span>
    </div>
    <div class="q-body">
      <p class="q-prompt">${richText(p.prompt)}</p>
      ${codeBlock(p)}
      ${body}
      ${reveal}
    </div>
    <div class="q-foot js-foot"></div>
  </article>`;
}

/* -------------------------------------------------------------- practice */

function matchesFilters(p) {
  const f = state.filters;
  if (f.topics.size && !f.topics.has(p.topic)) return false;
  if (f.diffs.size && !f.diffs.has(p.difficulty)) return false;
  if (f.types.size && !f.types.has(p.type)) return false;
  return true;
}

function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** Unsolved problems come first so practice keeps moving forward. */
function buildQueue() {
  const pool = state.bank.problems.filter(matchesFilters);
  const fresh = shuffle(pool.filter((p) => !isSolved(p.id)));
  const done = shuffle(pool.filter((p) => isSolved(p.id)));
  state.queue = [...fresh, ...done];
  state.qIndex = 0;
  state.picked = null;
  state.revealed = false;
}

function renderFilters() {
  const f = state.filters;
  const chip = (label, group, value, attr = '') =>
    `<button class="chip ${f[group].has(value) ? 'is-on' : ''}" ${attr}
      data-fgroup="${group}" data-fvalue="${value}">${label}</button>`;

  $('#filters').innerHTML = `
    <div class="filter-group"><label>Topic</label>
      ${state.bank.topics.map((t) => chip(t, 'topics', t)).join('')}
    </div>
    <div class="filter-group"><label>Level</label>
      ${DIFFS.map((d) => chip(d, 'diffs', d, `data-diff="${d}"`)).join('')}
    </div>
    <div class="filter-group"><label>Type</label>
      ${chip('multiple choice', 'types', 'mcq')}${chip('free response', 'types', 'frq')}
    </div>`;

  $$('#filters .chip').forEach((el) => {
    el.onclick = () => {
      const set = state.filters[el.dataset.fgroup];
      set.has(el.dataset.fvalue) ? set.delete(el.dataset.fvalue) : set.add(el.dataset.fvalue);
      buildQueue();
      renderFilters();
      renderPractice();
    };
  });
}

function renderPractice() {
  const stage = $('#practiceStage');
  if (!state.queue.length) {
    stage.innerHTML = `<div class="panel"><div class="empty">
      No problems match these filters. Try clearing one.</div></div>`;
    $('#practiceSub').textContent = '0 problems selected';
    return;
  }

  const p = state.queue[state.qIndex];
  const solvedInQueue = state.queue.filter((q) => isSolved(q.id)).length;
  $('#practiceSub').innerHTML =
    `Problem <strong>${state.qIndex + 1}</strong> of ${state.queue.length}
     &nbsp;·&nbsp; ${solvedInQueue} solved in this set`;

  stage.innerHTML = questionCard(p, {
    picked: state.picked, revealed: state.revealed, draft: state.draft,
  });

  $$('.choice', stage).forEach((el) => {
    el.onclick = () => {
      state.picked = Number(el.dataset.choice);
      renderPractice();
    };
  });

  const foot = $('.js-foot', stage);
  if (p.type === 'mcq') {
    foot.innerHTML = state.revealed
      ? `<button class="primary-btn" id="nextBtn">Next problem
           <svg viewBox="0 0 24 24"><path d="M5 12h12l-5-5 1.4-1.4L20.8 12l-7.4 7.4L12 18l5-5H5z"/></svg>
         </button>
         <button class="ghost-btn wide" id="skipBtn">Skip</button>
         <span class="spacer"></span>
         <span class="kbd-hint"><span class="kbd">Enter</span> next</span>`
      : `<button class="primary-btn" id="checkBtn" ${state.picked === null ? 'disabled' : ''}>
           Check answer</button>
         <button class="ghost-btn wide" id="skipBtn">Skip</button>
         <span class="spacer"></span>
         <span class="kbd-hint"><span class="kbd">1</span>–<span class="kbd">4</span> pick
           &nbsp;·&nbsp; <span class="kbd">Enter</span> check</span>`;
  } else {
    foot.innerHTML = state.revealed
      ? `<button class="primary-btn" id="nextBtn">Next problem</button>
         <button class="ghost-btn wide" id="gotItBtn">I got it right</button>
         <button class="ghost-btn wide" id="missedBtn">I missed it</button>`
      : `<button class="primary-btn" id="showBtn">Show solution</button>
         <button class="ghost-btn wide" id="skipBtn">Skip</button>
         <span class="spacer"></span>
         <span class="kbd-hint">Self-graded — write it out first.</span>`;
  }

  // Scoped to `stage`: the exam card renders the same ids elsewhere in the DOM.
  const on = (id, fn) => { const el = $('#' + id, stage); if (el) el.onclick = fn; };
  on('checkBtn', checkAnswer);
  on('showBtn', () => {
    const ta = $('#frqInput', stage);
    state.draft = ta ? ta.value : '';
    state.revealed = true;
    renderPractice();
  });
  on('nextBtn', nextProblem);
  on('skipBtn', nextProblem);
  on('gotItBtn', () => { recordAttempt(p.id, true); nextProblem(); });
  on('missedBtn', () => { recordAttempt(p.id, false); nextProblem(); });
}

function checkAnswer() {
  if (state.picked === null || state.revealed) return;
  const p = state.queue[state.qIndex];
  state.revealed = true;
  recordAttempt(p.id, state.picked === p.answer);
  renderPractice();
}

function nextProblem() {
  state.qIndex++;
  state.picked = null;
  state.revealed = false;
  state.draft = '';
  if (state.qIndex >= state.queue.length) {
    buildQueue();
    toast('Set complete — reshuffled.');
  }
  renderPractice();
  $('.main').scrollTo({ top: 0, behavior: 'smooth' });
}

/* ------------------------------------------------------------- dashboard */

function bar(label, value, max, color) {
  const pct = max ? Math.round((value / max) * 100) : 0;
  return `<div class="bar-row">
    <span class="bar-label">${escapeHtml(label)}</span>
    <div class="bar-track"><div class="bar-fill" style="width:${pct}%${color ? `;background:${color}` : ''}"></div></div>
    <span class="bar-value">${value}/${max}</span>
  </div>`;
}

function statCard(label, value, note) {
  return `<div class="stat">
    <div class="stat-label">${label}</div>
    <div class="stat-value">${value}</div>
    ${note ? `<div class="stat-note">${note}</div>` : ''}
  </div>`;
}

function renderDashboard() {
  const s = stats();
  $('#statRow').innerHTML = [
    statCard('Problems', state.bank.count.toLocaleString(), `${state.bank.stats.byType.frq} free response`),
    statCard('Solved', s.solved.toLocaleString(), `${Math.round((s.solved / s.count) * 100)}% of the bank`),
    statCard('Accuracy', s.total ? `${s.accuracy}%` : '—', `${s.total} answered`),
    statCard('Best streak', progress.best, `current ${progress.streak}`),
  ].join('');

  const colors = { easy: 'var(--easy)', medium: 'var(--medium)', hard: 'var(--hard)' };

  $('#topicBars').innerHTML = state.bank.topics.map((t) => {
    const ts = stats((p) => p.topic === t);
    return bar(t, ts.solved, ts.count);
  }).join('');

  $('#diffBars').innerHTML = DIFFS.map((d) => {
    const ds = stats((p) => p.difficulty === d);
    return bar(d, ds.solved, ds.count, colors[d]);
  }).join('');

  $('#topicGrid').innerHTML = state.bank.topics.map((t) => {
    const ts = stats((p) => p.topic === t);
    return `<button class="topic-card" data-topic="${escapeHtml(t)}">
      <strong>${escapeHtml(t)}</strong>
      <span>${ts.count} problems · ${ts.solved} solved</span>
    </button>`;
  }).join('');

  $$('#topicGrid .topic-card').forEach((el) => {
    el.onclick = () => {
      state.filters.topics = new Set([el.dataset.topic]);
      buildQueue();
      renderFilters();
      renderPractice();
      setView('practice');
    };
  });

  $('#dashSub').textContent = s.attempted
    ? `${s.attempted} problems attempted · ${s.solved} solved.`
    : 'Nothing attempted yet — start anywhere.';
}

function renderStreak() {
  $('#streakText').textContent = `${progress.streak} streak`;
}

/* ---------------------------------------------------------------- browse */

function browseMatches() {
  const q = state.browse.query.trim().toLowerCase();
  const { topics, diffs } = state.browse;
  return state.bank.problems.filter((p) => {
    if (topics.size && !topics.has(p.topic)) return false;
    if (diffs.size && !diffs.has(p.difficulty)) return false;
    if (!q) return true;
    return (p.title + ' ' + p.prompt + ' ' + (p.code || '') + ' ' +
            p.tags.join(' ') + ' ' + p.id).toLowerCase().includes(q);
  });
}

function renderBrowseFilters() {
  const b = state.browse;
  const chip = (label, group, value, attr = '') =>
    `<button class="chip ${b[group].has(value) ? 'is-on' : ''}" ${attr}
      data-bgroup="${group}" data-bvalue="${value}">${label}</button>`;

  $('#browseFilters').innerHTML = `
    <div class="filter-group"><label>Topic</label>
      ${state.bank.topics.map((t) => chip(t, 'topics', t)).join('')}
    </div>
    <div class="filter-group"><label>Level</label>
      ${DIFFS.map((d) => chip(d, 'diffs', d, `data-diff="${d}"`)).join('')}
    </div>`;

  $$('#browseFilters .chip').forEach((el) => {
    el.onclick = () => {
      const set = state.browse[el.dataset.bgroup];
      set.has(el.dataset.bvalue) ? set.delete(el.dataset.bvalue) : set.add(el.dataset.bvalue);
      state.browse.limit = 40;
      renderBrowseFilters();
      renderBrowse();
    };
  });
}

function problemRow(p) {
  const a = attemptOf(p.id);
  const mark = isSolved(p.id) ? '<span class="tag solved">✓</span>'
    : a ? '<span class="tag hard">missed</span>' : '';
  const preview = (p.code || p.prompt).split('\n')[0].slice(0, 90);
  return `<button class="browse-row" data-open="${p.id}">
    ${difficultyTag(p.difficulty)}
    <span class="tag">${escapeHtml(p.topic)}</span>
    <span class="row-title">${escapeHtml(p.title)}<span>${escapeHtml(preview)}</span></span>
    ${mark}
    <span class="q-id">${p.id}</span>
  </button>`;
}

function renderBrowse() {
  const hits = browseMatches();
  const shown = hits.slice(0, state.browse.limit);
  $('#browseSub').textContent =
    `${hits.length.toLocaleString()} of ${state.bank.count.toLocaleString()} problems`;

  $('#browseList').innerHTML = shown.length
    ? shown.map(problemRow).join('') +
      (hits.length > shown.length
        ? `<button class="ghost-btn wide more-btn" id="moreBtn">Show more
             (${hits.length - shown.length} remaining)</button>`
        : '')
    : '<div class="empty">Nothing matches that search.</div>';

  $$('#browseList .browse-row').forEach((el) => {
    el.onclick = () => openSingle(el.dataset.open);
  });
  const more = $('#moreBtn');
  if (more) more.onclick = () => { state.browse.limit += 60; renderBrowse(); };
}

/** Sends one specific problem to the practice stage. */
function openSingle(id) {
  const p = state.byId.get(id);
  if (!p) return;
  state.queue = [p, ...shuffle(state.bank.problems.filter((q) => q.id !== id)).slice(0, 40)];
  state.qIndex = 0;
  state.picked = null;
  state.revealed = false;
  state.draft = '';
  renderPractice();
  setView('practice');
}

/* ------------------------------------------------------------------ exam */

const EXAM_SIZES = [10, 20, 40];
const EXAM_MINUTES = { 10: 15, 20: 30, 40: 60 };

function renderExamSetup() {
  const cfg = state.examCfg || (state.examCfg = { size: 20, topics: new Set(), diffs: new Set() });
  const chip = (label, on, group, value, attr = '') =>
    `<button class="chip ${on ? 'is-on' : ''}" data-egroup="${group}"
      data-evalue="${value}" ${attr}>${label}</button>`;

  const pool = examPool().length;

  $('#examStage').innerHTML = `
    <div class="exam-setup">
      <div class="setup-card"><h3>Length</h3><div class="setup-opts">
        ${EXAM_SIZES.map((n) => chip(`${n} questions`, cfg.size === n, 'size', n)).join('')}
      </div></div>
      <div class="setup-card"><h3>Topics</h3><div class="setup-opts">
        ${state.bank.topics.map((t) => chip(t, cfg.topics.has(t), 'topics', t)).join('')}
      </div></div>
      <div class="setup-card"><h3>Difficulty</h3><div class="setup-opts">
        ${DIFFS.map((d) => chip(d, cfg.diffs.has(d), 'diffs', d, `data-diff="${d}"`)).join('')}
      </div></div>
    </div>
    <div class="panel" style="margin-top:18px">
      <div class="panel-head">
        <h2>${cfg.size} questions · ${EXAM_MINUTES[cfg.size]} minutes</h2>
        <span class="hint">${pool.toLocaleString()} problems in pool</span>
      </div>
      <p class="sub" style="margin-bottom:16px">
        Multiple choice only. You will not see whether an answer was right until
        the exam is scored, and the timer does not pause.
      </p>
      <button class="primary-btn" id="examStartBtn" ${pool < cfg.size ? 'disabled' : ''}>
        Begin exam
        <svg viewBox="0 0 24 24"><path d="M5 12h12l-5-5 1.4-1.4L20.8 12l-7.4 7.4L12 18l5-5H5z"/></svg>
      </button>
    </div>`;

  $$('#examStage .chip').forEach((el) => {
    el.onclick = () => {
      const g = el.dataset.egroup;
      if (g === 'size') cfg.size = Number(el.dataset.evalue);
      else {
        const set = cfg[g];
        set.has(el.dataset.evalue) ? set.delete(el.dataset.evalue) : set.add(el.dataset.evalue);
      }
      renderExamSetup();
    };
  });
  $('#examStartBtn').onclick = startExam;
}

function examPool() {
  const cfg = state.examCfg || { topics: new Set(), diffs: new Set() };
  return state.bank.problems.filter((p) =>
    p.type === 'mcq' &&
    (!cfg.topics.size || cfg.topics.has(p.topic)) &&
    (!cfg.diffs.size || cfg.diffs.has(p.difficulty)));
}

function startExam() {
  const cfg = state.examCfg;
  const picks = shuffle(examPool()).slice(0, cfg.size);
  state.exam = {
    problems: picks,
    answers: new Array(picks.length).fill(null),
    index: 0,
    endsAt: Date.now() + EXAM_MINUTES[cfg.size] * 60_000,
    done: false,
  };
  $('#examTimer').hidden = false;
  $('#examQuitBtn').hidden = false;
  state.examTick = setInterval(tickExam, 1000);
  tickExam();
  renderExamQuestion();
}

function tickExam() {
  if (!state.exam || state.exam.done) return;
  const left = Math.max(0, state.exam.endsAt - Date.now());
  const m = String(Math.floor(left / 60000)).padStart(2, '0');
  const s = String(Math.floor((left % 60000) / 1000)).padStart(2, '0');
  const t = $('#examTimer');
  t.textContent = `${m}:${s}`;
  t.classList.toggle('warn', left < 120_000);
  if (left === 0) finishExam();
}

function renderExamQuestion() {
  const ex = state.exam;
  const p = ex.problems[ex.index];
  const stage = $('#examStage');

  const dots = ex.problems.map((_, i) => {
    const cls = i === ex.index ? 'current' : ex.answers[i] !== null ? 'done' : '';
    return `<span class="exam-dot ${cls}"></span>`;
  }).join('');

  stage.innerHTML = `
    <div class="exam-progress">
      <span class="hint">Q${ex.index + 1} / ${ex.problems.length}</span>
      <div class="exam-dots">${dots}</div>
      <span class="hint">${ex.answers.filter((a) => a !== null).length} answered</span>
    </div>
    ${questionCard(p, { picked: ex.answers[ex.index], revealed: false, examMode: true })}`;

  $$('.choice', stage).forEach((el) => {
    el.onclick = () => {
      ex.answers[ex.index] = Number(el.dataset.choice);
      renderExamQuestion();
    };
  });

  const last = ex.index === ex.problems.length - 1;
  $('.js-foot', stage).innerHTML = `
    <button class="ghost-btn wide" id="examPrev" ${ex.index === 0 ? 'disabled' : ''}>Back</button>
    ${last
      ? '<button class="primary-btn" id="examSubmit">Submit exam</button>'
      : '<button class="primary-btn" id="examNext">Next</button>'}
    <span class="spacer"></span>
    <span class="kbd-hint"><span class="kbd">1</span>–<span class="kbd">4</span> pick
      &nbsp;·&nbsp; <span class="kbd">Enter</span> next</span>`;

  const prev = $('#examPrev', stage);
  if (prev) prev.onclick = () => { ex.index--; renderExamQuestion(); };
  const next = $('#examNext', stage);
  if (next) next.onclick = () => { ex.index++; renderExamQuestion(); };
  const sub = $('#examSubmit', stage);
  if (sub) sub.onclick = finishExam;

  $('.main').scrollTo({ top: 0, behavior: 'smooth' });
}

function finishExam() {
  const ex = state.exam;
  if (!ex || ex.done) return;
  ex.done = true;
  clearInterval(state.examTick);
  $('#examTimer').hidden = true;
  $('#examQuitBtn').hidden = true;

  let right = 0;
  ex.problems.forEach((p, i) => {
    const ok = ex.answers[i] === p.answer;
    if (ok) right++;
    // Exam answers update per-problem history but not the practice streak.
    if (ex.answers[i] !== null) recordAttempt(p.id, ok, false);
  });

  const pct = Math.round((right / ex.problems.length) * 100);
  const result = {
    at: Date.now(), right, total: ex.problems.length, pct,
    topics: [...new Set(ex.problems.map((p) => p.topic))],
  };
  progress.exams.unshift(result);
  progress.exams = progress.exams.slice(0, 12);
  saveProgress();
  if (window.codedrillSync) {
    window.codedrillSync.pushExam(result);
    window.codedrillSync.pushStats();
  }

  const color = pct >= 80 ? 'var(--ok)' : pct >= 60 ? 'var(--medium)' : 'var(--bad)';
  const byTopic = {};
  ex.problems.forEach((p, i) => {
    const t = (byTopic[p.topic] ||= { right: 0, total: 0 });
    t.total++;
    if (ex.answers[i] === p.answer) t.right++;
  });

  $('#examStage').innerHTML = `
    <div class="panel" style="text-align:center">
      <div class="score-ring" style="color:${color};border:6px solid ${color}">
        ${pct}%<small>${right} of ${ex.problems.length}</small>
      </div>
      <p class="sub">${pct >= 80 ? 'Strong work.' : pct >= 60 ? 'Solid — review the misses below.' : 'Worth another pass at these topics.'}</p>
    </div>
    <div class="panel">
      <div class="panel-head"><h2>By topic</h2></div>
      <div class="bars">${Object.entries(byTopic)
        .map(([t, v]) => bar(t, v.right, v.total)).join('')}</div>
    </div>
    <div class="panel">
      <div class="panel-head"><h2>Review every question</h2></div>
      <div class="browse-list">${ex.problems.map((p, i) => {
        const ok = ex.answers[i] === p.answer;
        const chosen = ex.answers[i] === null ? 'skipped' : LETTERS[ex.answers[i]];
        return `<button class="browse-row" data-open="${p.id}">
          <span class="tag ${ok ? 'solved' : 'hard'}">${ok ? '✓' : '✕'}</span>
          ${difficultyTag(p.difficulty)}
          <span class="row-title">${escapeHtml(p.title)}
            <span>your answer: ${chosen} · correct: ${LETTERS[p.answer]}</span></span>
          <span class="q-id">${p.id}</span>
        </button>`;
      }).join('')}</div>
    </div>
    <button class="primary-btn" id="examAgain">New exam</button>`;

  $$('#examStage .browse-row').forEach((el) => {
    el.onclick = () => openSingle(el.dataset.open);
  });
  $('#examAgain').onclick = () => { state.exam = null; renderExamSetup(); };

  renderDashboard();
  renderProgress();
}

function quitExam() {
  if (!state.exam || state.exam.done) return;
  if (!confirm('End this exam and score it now?')) return;
  finishExam();
}

/* -------------------------------------------------------------- progress */

function renderProgress() {
  const s = stats();
  $('#progStatRow').innerHTML = [
    statCard('Solved', s.solved.toLocaleString(), `of ${s.count.toLocaleString()}`),
    statCard('Accuracy', s.total ? `${s.accuracy}%` : '—', `${s.right}/${s.total} correct`),
    statCard('Current streak', progress.streak, `best ${progress.best}`),
    statCard('Exams taken', progress.exams.length, ''),
  ].join('');

  $('#progTopicBars').innerHTML = state.bank.topics.map((t) => {
    const ts = stats((p) => p.topic === t);
    return bar(t, ts.right, ts.total || 1);
  }).join('');

  const missed = state.bank.problems.filter((p) => isMissed(p.id)).slice(0, 25);
  $('#reviewList').innerHTML = missed.length
    ? missed.map(problemRow).join('')
    : '<div class="empty">Nothing to review — no missed problems yet.</div>';
  $$('#reviewList .browse-row').forEach((el) => {
    el.onclick = () => openSingle(el.dataset.open);
  });

  $('#examHistory').innerHTML = progress.exams.length
    ? progress.exams.map((e) => {
        const color = e.pct >= 80 ? 'var(--ok)' : e.pct >= 60 ? 'var(--medium)' : 'var(--bad)';
        return `<div class="hist-row">
          <span class="grade" style="color:${color}">${e.pct}%</span>
          <span>${e.right}/${e.total}</span>
          <span class="hint">${e.topics.join(', ')}</span>
          <span class="hint" style="margin-left:auto">${new Date(e.at).toLocaleDateString()}</span>
        </div>`;
      }).join('')
    : '<div class="empty">No exams yet.</div>';
}

/* ----------------------------------------------------------------- chrome */

function setView(view) {
  state.view = view;
  $$('.view').forEach((el) => el.classList.toggle('is-active', el.dataset.view === view));
  $$('.nav-item').forEach((el) => el.classList.toggle('is-active', el.dataset.view === view));
  if (view === 'dash') renderDashboard();
  if (view === 'browse') renderBrowse();
  if (view === 'progress') renderProgress();
  if (view === 'exam' && (!state.exam || state.exam.done)) renderExamSetup();
  $('.main').scrollTo({ top: 0 });
}

let toastTimer;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2200);
}

function applyTheme(theme, sync = false) {
  document.documentElement.dataset.theme = theme;
  progress.theme = theme;
  saveProgress();
  if (sync && window.codedrillSync) window.codedrillSync.pushStats();
}

function onKey(e) {
  // `e.target` is the document itself for synthetic events, which has no .matches.
  if (e.target instanceof Element && e.target.matches('input, textarea')) return;

  const inExam = state.view === 'exam' && state.exam && !state.exam.done;
  const inPractice = state.view === 'practice' && state.queue.length;
  if (!inExam && !inPractice) return;

  // Both stages live in the DOM at once, so every lookup must be scoped to the
  // visible one or keystrokes drive the hidden card.
  const root = inExam ? $('#examStage') : $('#practiceStage');

  if (e.key >= '1' && e.key <= '4') {
    const btn = $(`.choice[data-choice="${Number(e.key) - 1}"]`, root);
    if (btn && !btn.disabled) { btn.click(); e.preventDefault(); }
    return;
  }
  if (e.key === 'Enter') {
    const btn = $('#checkBtn:not([disabled])', root) || $('#nextBtn', root) ||
                $('#examNext', root) || $('#examSubmit', root) || $('#showBtn', root);
    if (btn) { btn.click(); e.preventDefault(); }
    return;
  }
  if (inExam && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
    const b = $(e.key === 'ArrowRight' ? '#examNext' : '#examPrev', root);
    if (b && !b.disabled) b.click();
  }
}

/* -------------------------------------------------------------- bootstrap */

/** Called by auth.js once a Supabase session exists. */
async function startApp() {
  let bank;
  try {
    const res = await fetch('data/problems.json');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    bank = await res.json();
  } catch (err) {
    $('#boot').innerHTML =
      `<p style="max-width:44ch;text-align:center">Could not load the problem bank
       (${escapeHtml(err.message)}).<br><br>Open this app through a local server —
       <code>python3 -m http.server</code> in the project folder — rather than
       double-clicking the file.</p>`;
    return;
  }

  state.bank = bank;
  bank.problems.forEach((p) => state.byId.set(p.id, p));

  applyTheme(progress.theme || 'dark');
  $('#brandCount').textContent = `${bank.count.toLocaleString()} problems`;

  $$('.nav-item').forEach((el) => { el.onclick = () => setView(el.dataset.view); });
  $$('[data-jump]').forEach((el) => { el.onclick = () => setView(el.dataset.jump); });
  $('#themeBtn').onclick = () =>
    applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark', true);
  $('#reshuffleBtn').onclick = () => { buildQueue(); renderPractice(); toast('Reshuffled.'); };
  $('#examQuitBtn').onclick = quitExam;
  $('#searchInput').oninput = (e) => {
    state.browse.query = e.target.value;
    state.browse.limit = 40;
    renderBrowse();
  };
  $('#resetBtn').onclick = () => {
    if (!confirm('Erase all progress, streaks and exam history? This also clears it on every device you use.')) return;
    if (window.codedrillSync) window.codedrillSync.clearRemoteProgress();
    progress.attempts = {};
    progress.streak = 0;
    progress.best = 0;
    progress.exams = [];
    saveProgress();
    renderStreak();
    renderDashboard();
    renderProgress();
    buildQueue();
    renderPractice();
    toast('Progress cleared.');
  };
  document.addEventListener('keydown', onKey);

  buildQueue();
  renderFilters();
  renderPractice();
  renderBrowseFilters();
  renderDashboard();
  renderStreak();

  $('#boot').hidden = true;
  $('#shell').hidden = false;
  if (window.codedrillFlushToast) window.codedrillFlushToast();
}
