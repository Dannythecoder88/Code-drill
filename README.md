# CodeDrill — AP CS practice app

A self-contained practice app with **1,229 problems** across Java, Python, arrays,
loops and general CS concepts, in three difficulty tiers. No build step, no
dependencies, no network calls.

```bash
./run.sh          # serves on http://localhost:8731 and opens a browser
```

Or manually: `python3 -m http.server 8731` and open `index.html`. It must be
served over HTTP — opening the file directly will fail, because the app fetches
the problem bank as JSON.

## Accounts (Supabase)

Sign-in is required; progress syncs to the database so it follows a user across
devices.

**One-time setup:** open the [SQL Editor](https://supabase.com/dashboard/project/uwqwkawxdtokfeoobwtl/sql/new),
paste the contents of `supabase/schema.sql`, and Run. That creates three tables
(`attempts`, `user_stats`, `exam_results`) with Row Level Security enabled.

`config.js` holds the project URL and publishable key. Both are safe in client
code — the publishable key is meant to be public, and access is enforced by the
RLS policies, which restrict every row to `auth.uid() = user_id`. **Never** put a
`sb_secret_...` service-role key in this project; it bypasses RLS and everything
in a static site is public.

Sign-in uses real email addresses, and **new accounts must verify their email**
before they can sign in. That is enforced by Supabase, not the app, so keep these
dashboard settings in place:

- Authentication → Sign In / Providers → Email → **Confirm email: on**
- Authentication → URL Configuration → add the app's address (e.g.
  `http://localhost:8731/**` and your deployed URL) to **Redirect URLs**, so the
  confirmation link returns users to the app signed in.

Supabase's built-in mailer is rate-limited to a few emails an hour; for real use,
set up custom SMTP under Authentication → Emails.

### Seeding test users

```bash
node tools/seed_users.mjs 25              # 25 users, credentials to test-users.csv
node tools/seed_users.mjs 10 --prefix qa  # qa001 … qa010
node tools/seed_users.mjs --check         # probe config, create nothing
```

With "Confirm email" on, seeded users can't receive a confirmation email, so pass
a service-role key and the script uses the admin API to create users that are
already confirmed:

```bash
SUPABASE_SECRET_KEY='sb_secret_…' node tools/seed_users.mjs 25
```

That key is read from the environment only. Never put it in `config.js` — that
file ships to the browser, and a service-role key bypasses RLS entirely.

If sync fails the app falls back to `localStorage` and keeps working offline;
progress is pushed on the next successful load. The local cache is kept per
account (`codex.progress.v1:<user id>`), so switching accounts on one browser
never carries progress across, and a new account always starts empty.

## About the questions

These are **AP-style** problems written to match the format and topic coverage of
the AP Computer Science A and AP CSP exams — code-tracing multiple choice, the
familiar distractor patterns, and free-response method-writing prompts.

They are **not** reproductions of actual College Board exam questions, which are
copyrighted. For genuine released exams, go to the source: College Board
publishes past free-response questions with scoring guidelines at
[apcentral.collegeboard.org](https://apcentral.collegeboard.org). This app is
built to drill the same skills those exams test.

## What's in the bank

| Topic       | Problems |                | Tier   | Problems |
|-------------|---------:|----------------|--------|---------:|
| Java        |      427 |                | easy   |      395 |
| Arrays      |      269 |                | medium |      590 |
| Python      |      197 |                | hard   |      244 |
| CS Concepts |      199 |                |        |          |
| Loops       |      137 |                |        |          |

1,191 multiple choice + 38 free response. Coverage includes integer division and
operator precedence, String methods, casting, ArrayList mechanics, inheritance
and dynamic dispatch, constructor ordering, recursion tracing, parameter passing,
Python slicing/comprehensions/aliasing/closures, 2D arrays, sorting and binary
search traces, off-by-one bugs, Big-O, number systems, boolean logic, and AP CSP
topics (compression, packets, encryption, bias, parallelism, undecidability).

Every problem carries a written explanation — not just the right answer, but why
the tempting wrong answer is tempting.

## Features

- **Practice** — filter by topic, tier and question type; unsolved problems are
  served first. Keys `1`–`4` pick an answer, `Enter` checks and advances.
- **Exam mode** — timed 10/20/40-question sets with no feedback until you submit,
  then a per-topic breakdown and full question review.
- **Browse** — full-text search across prompts, code and tags.
- **Progress** — per-topic accuracy, streaks, a "needs review" list of everything
  you've missed, and exam history. Stored in `localStorage`; nothing leaves the
  browser.
- Light and dark themes, responsive down to mobile widths.

## How correctness is checked

The generators compute expected answers by simulating language semantics in
Python. That simulation is then checked against the real thing:

```bash
python3 tools/build_bank.py       # regenerate data/problems.json
python3 tools/verify_java.py      # compile + run 651 snippets on a real JVM
python3 tools/verify_python.py    # exec 187 snippets on a real interpreter
```

**838 of 1,229 problems (68%) are verified against actual runtimes** — the answer
stored in the bank is compared to what Java and Python really print. The
remaining problems are conceptual (Big-O, definitions, AP CSP) or descriptive
("what does this loop do?") and have no single printable output.

`build_bank.py` also validates structure: exactly four distinct non-empty choices
per MCQ, an in-range answer index, and a non-empty explanation on every problem.

This is how the one genuinely wrong question in the bank got caught — a CPython
integer-caching gotcha that doesn't reproduce inside a single module, because the
compiler folds both `257` literals into one constant. It was removed rather than
shipped.

## Layout

```
index.html            markup and view shells
styles.css            design tokens, light/dark themes
app.js                all app logic; no framework
data/problems.json    the generated bank (637 KB)
tools/
  build_bank.py       assembles + validates the bank
  gen_core.py         shared MCQ/FRQ builders, distractor helpers
  gen_java.py         Java families        gen_python.py   Python families
  gen_arrays.py       array families       gen_loops.py    loop families
  gen_cs.py           CS-concept families
  verify_java.py      JVM verification     verify_python.py  interpreter verification
```

Problems are generated from ~50 parameterized template families rather than
written out by hand, which is what makes a bank this size maintainable: fix a
family, and every problem derived from it is corrected on the next build. Ids are
stable across rebuilds (`java-m-0009`, `py-h-0011`), so saved progress survives.

To add problems, write a new family function in the relevant `gen_*.py`, append
it to that module's `FAMILIES` list, and rerun `build_bank.py`.
