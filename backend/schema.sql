-- Run this once in Supabase: SQL Editor -> New query -> paste -> Run
-- (If you created tables from an older version, first run:  drop table if exists profiles, jobs;)

-- Every player: Task 1 profile, Task 2 AI analysis, Task 3 job matches
create table if not exists profiles (
    id          uuid primary key default gen_random_uuid(),
    created_at  timestamptz not null default now(),
    name        text,
    stage       text,             -- student / fresher / working / switcher
    career      text,             -- career the player confirmed
    profile     jsonb not null,   -- Task 1: education, skills, experience, interests, soft skills, matches
    analysis    jsonb,            -- Task 2: strengths, transferable skills, reasoning, gap plan, roadmap
    jobs        jsonb             -- Task 3: ranked job matches shown to the player
);

-- Structured job database collected from MyCareersFuture (Task 3)
create table if not exists jobs (
    id               text primary key,   -- MyCareersFuture job uuid
    search_term      text not null,
    title            text,
    company          text,
    salary_min       integer,
    salary_max       integer,
    salary_type      text,
    min_experience   integer,
    skills           jsonb,
    position_level   text,
    employment_type  text,
    location         text,
    description      text,
    url              text,
    posted_date      date,
    expiry_date      date,
    fetched_at       timestamptz not null default now()
);
create index if not exists jobs_search_idx on jobs (search_term, fetched_at);

-- Lock both tables: only the backend (service role key) can read or write them
alter table profiles enable row level security;
alter table jobs enable row level security;

-- Career catalogue (seeded from data/careers.json by seed_catalog.py)
create table if not exists careers (
    id           text primary key,
    name         text not null,
    emoji        text,
    category     text not null,     -- tech, health, design ... (see data/careers.json "categories")
    traits       jsonb not null,    -- e.g. {"tech": 3, "analytic": 2}
    skills       jsonb not null,    -- 5 key skills
    search       text,              -- job search term for MyCareersFuture
    path_type    text not null,     -- open / bridge / degree
    path_fields  jsonb not null,    -- fields of study that lead straight into it
    route        text               -- the usual way into this career
);

-- Scenario question bank (seeded from data/questions.json by seed_catalog.py)
create table if not exists questions (
    id        text primary key,
    position  integer not null,     -- display order (openers first)
    emoji     text,
    text      text not null,
    stages    jsonb,                -- null = asked to everyone, else e.g. ["student", "fresher"]
    options   jsonb not null        -- 8 options: [{"label": "...", "traits": {"people": 3}}, ...]
);

alter table careers enable row level security;
alter table questions enable row level security;

-- One row per AI or job call: the shared rate limit and the daily AI cap (old rows are deleted automatically)
create table if not exists api_calls (
    id    bigint generated always as identity primary key,
    at    timestamptz not null default now(),
    ip    text not null,
    path  text not null
);
create index if not exists api_calls_ip_idx on api_calls (ip, path, at);
create index if not exists api_calls_at_idx on api_calls (path, at);
alter table api_calls enable row level security;
