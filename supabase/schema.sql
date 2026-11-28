-- CodeDrill — database schema
--
-- Paste the whole file into the Supabase SQL Editor and hit Run.
-- Safe to run more than once.
--
-- Every table is protected by Row Level Security: a signed-in user can read and
-- write only rows whose user_id matches their own auth.uid(). Without a valid
-- session, these tables are completely inaccessible.

-- ---------------------------------------------------------------- tables --

-- One row per (user, problem). Counts accumulate across attempts.
create table if not exists public.attempts (
  user_id       uuid        not null references auth.users (id) on delete cascade,
  problem_id    text        not null,
  correct_count integer     not null default 0,
  wrong_count   integer     not null default 0,
  last_at       timestamptz not null default now(),
  primary key (user_id, problem_id)
);

-- One row per user: streaks and UI preferences.
create table if not exists public.user_stats (
  user_id     uuid        primary key references auth.users (id) on delete cascade,
  streak      integer     not null default 0,
  best_streak integer     not null default 0,
  theme       text        not null default 'dark',
  updated_at  timestamptz not null default now()
);

-- One row per completed exam.
create table if not exists public.exam_results (
  id       bigint      generated always as identity primary key,
  user_id  uuid        not null references auth.users (id) on delete cascade,
  taken_at timestamptz not null default now(),
  correct  integer     not null,
  total    integer     not null,
  pct      integer     not null,
  topics   text[]      not null default '{}'
);

create index if not exists exam_results_user_taken_idx
  on public.exam_results (user_id, taken_at desc);

-- ------------------------------------------------------------------ RLS --

alter table public.attempts     enable row level security;
alter table public.user_stats   enable row level security;
alter table public.exam_results enable row level security;

drop policy if exists "own attempts"     on public.attempts;
drop policy if exists "own stats"        on public.user_stats;
drop policy if exists "own exam results" on public.exam_results;

-- `for all` covers select / insert / update / delete.
-- `using` gates which existing rows are visible; `with check` gates what may be
-- written, which is what stops a user writing rows under someone else's id.
--
-- auth.uid() is wrapped in a subselect so Postgres evaluates it once per query
-- instead of once per row — a bare `auth.uid() = user_id` gets markedly slower
-- as a table grows.
create policy "own attempts" on public.attempts
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

create policy "own stats" on public.user_stats
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

create policy "own exam results" on public.exam_results
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
