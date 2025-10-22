-- Create trends table
create table if not exists trends (
    id uuid primary key default uuid_generate_v4(),
    article_id uuid references raw_articles(id) on delete cascade,
    score numeric not null,
    rank integer not null,
    trending_topic text,
    created_at timestamp with time zone default now(),
    updated_at timestamp with time zone default now()
);

-- Index for better query performance
create index if not exists idx_trends_article on trends(article_id);
create index if not exists idx_trends_score on trends(score desc);
create index if not exists idx_trends_rank on trends(rank);

-- RLS policy
alter table trends enable row level security;
create policy "Trends are viewable by everyone"
    on trends for select
    using (true);