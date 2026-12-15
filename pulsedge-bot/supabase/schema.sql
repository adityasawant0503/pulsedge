-- PulsEdge portfolios: run this once in the Supabase SQL editor (Project -> SQL editor -> New query -> paste -> Run).
--
-- What is stored: a random private key the client's browser made, their stock list (symbols and quantities), and, once they
-- press Start in Telegram, their Telegram chat id. Nothing else: no name, email or broker details.
--
-- The browser never touches the table. It can only call the three functions below with its own key; the table itself is locked
-- (row level security with no policies, and no privileges for the public roles). The bot uses the service key, which stays in
-- GitHub secrets and bypasses row level security.

create table if not exists public.portfolios (
  token          text primary key check (char_length(token) between 24 and 64 and token ~ '^[A-Za-z0-9_-]+$'),
  holdings       jsonb not null default '[]'::jsonb check (jsonb_typeof(holdings) = 'array' and jsonb_array_length(holdings) <= 200),
  chat_id        bigint,                                  -- set by the bot when the client presses Start in Telegram
  digest         boolean not null default true,           -- the client can switch messages off with /stop
  consent_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now(),
  last_digest_at timestamptz
);
create index if not exists portfolios_chat_idx on public.portfolios (chat_id);

alter table public.portfolios enable row level security;
revoke all on public.portfolios from anon, authenticated;

create or replace function public.pe_save(p_token text, p_holdings jsonb)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if p_token is null or p_token !~ '^[A-Za-z0-9_-]{24,64}$' then raise exception 'bad token'; end if;
  if jsonb_typeof(p_holdings) <> 'array' or jsonb_array_length(p_holdings) > 200 then raise exception 'bad holdings'; end if;
  insert into portfolios (token, holdings) values (p_token, p_holdings)
  on conflict (token) do update set holdings = excluded.holdings, updated_at = now();
  return true;
end $$;

create or replace function public.pe_status(p_token text)
returns json language sql security definer set search_path = public stable as $$
  select coalesce((select json_build_object('linked', chat_id is not null, 'digest', digest, 'count', jsonb_array_length(holdings))
                   from portfolios where token = p_token), json_build_object('linked', false, 'digest', false, 'count', 0));
$$;

create or replace function public.pe_delete(p_token text)
returns boolean language sql security definer set search_path = public as $$
  with d as (delete from portfolios where token = p_token returning 1) select exists (select 1 from d);
$$;

revoke all on function public.pe_save(text, jsonb), public.pe_status(text), public.pe_delete(text) from public;
grant execute on function public.pe_save(text, jsonb), public.pe_status(text), public.pe_delete(text) to anon;
