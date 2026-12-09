-- Run this once in the Supabase SQL editor of a new project.
-- The backend reads and writes the "courses" table with the signed-in user's JWT, so
-- row level security limits every user to their own rows.

create table if not exists public.courses (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid not null references auth.users (id) on delete cascade,
  topic      text not null,
  data       jsonb not null,
  created_at timestamptz not null default now()
);

create index if not exists courses_user_created_idx on public.courses (user_id, created_at desc);

alter table public.courses enable row level security;

create policy "own courses: select" on public.courses
  for select using (auth.uid() = user_id);
create policy "own courses: insert" on public.courses
  for insert with check (auth.uid() = user_id);
create policy "own courses: delete" on public.courses
  for delete using (auth.uid() = user_id);
