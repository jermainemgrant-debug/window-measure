alter table jobs add column if not exists access_token_hash text;
create index if not exists jobs_access_token_idx on jobs (id, access_token_hash);