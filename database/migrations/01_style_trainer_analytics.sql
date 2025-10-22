-- Enable UUID extension if not already enabled
create extension if not exists "uuid-ossp";

-- Style profiles table
create table if not exists style_profiles (
    id uuid primary key default uuid_generate_v4(),
    user_id text not null,
    name text not null,
    document_count integer not null,
    avg_document_length integer,
    tone_hints jsonb,
    style_prompt text not null,
    created_at timestamp with time zone default now(),
    updated_at timestamp with time zone default now()
);

-- Style documents table (stores text snippets from training docs)
create table if not exists style_documents (
    id uuid primary key default uuid_generate_v4(),
    profile_id uuid references style_profiles(id) on delete cascade,
    sequence integer not null,
    text_snippet text not null,
    created_at timestamp with time zone default now()
);

-- Style embeddings table (optional - stores vector embeddings if available)
create table if not exists style_embeddings (
    id uuid primary key default uuid_generate_v4(),
    profile_id uuid references style_profiles(id) on delete cascade,
    sequence integer not null,
    embedding jsonb not null,
    created_at timestamp with time zone default now()
);

-- Analytics events table
create table if not exists analytics_events (
    id uuid primary key default uuid_generate_v4(),
    event_type text not null,
    payload jsonb not null,
    timestamp timestamp with time zone not null,
    created_at timestamp with time zone default now()
);

-- Indexes for better query performance
create index if not exists idx_style_docs_profile on style_documents(profile_id);
create index if not exists idx_style_embeddings_profile on style_embeddings(profile_id);
create index if not exists idx_analytics_event_type on analytics_events(event_type);
create index if not exists idx_analytics_timestamp on analytics_events(timestamp desc);

-- Example analytics event types (for reference):
comment on table analytics_events is E'Stores all analytics events with timestamps and payloads.\nCommon event_types:\n- draft_generated\n- draft_reviewed\n- email_sent';

-- RLS Policies (customize based on your auth setup)
alter table style_profiles enable row level security;
alter table style_documents enable row level security;
alter table style_embeddings enable row level security;
alter table analytics_events enable row level security;

-- Basic RLS policy example (adapt to your needs)
create policy "Public profiles are viewable by everyone"
    on style_profiles for select
    using (true);

create policy "Users can insert their own profiles"
    on style_profiles for insert
    with check (auth.uid()::text = user_id);

-- Similar policies for documents/embeddings
create policy "Documents viewable by profile owner"
    on style_documents for select
    using (exists (
        select 1 from style_profiles
        where style_profiles.id = style_documents.profile_id
        and style_profiles.user_id = auth.uid()::text
    ));

-- Analytics accessible to all authenticated users
create policy "Analytics viewable by authenticated users"
    on analytics_events for select
    using (auth.role() = 'authenticated');