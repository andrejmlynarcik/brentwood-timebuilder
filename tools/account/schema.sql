-- The database behind online accounts: one saved town for each player and city. It lives in its own
-- Supabase project, not in Lovable's. Applied by hand; keep this file the same as what is live.

create table public.towns (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  city text not null check (city in ('brentwood', 'bratislava', 'london')),
  town jsonb not null check (jsonb_typeof(town) = 'object' and octet_length(town::text) < 3000000),
  rev bigint not null default 1,
  saved_at timestamptz not null default now(),
  primary key (user_id, city)
);

alter table public.towns enable row level security;

create policy "Players read their own towns" on public.towns
  for select to authenticated using (user_id = (select auth.uid()));
create policy "Players add their own towns" on public.towns
  for insert to authenticated with check (user_id = (select auth.uid()));
create policy "Players change their own towns" on public.towns
  for update to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

revoke all on public.towns from anon, authenticated;
grant select, insert, update on public.towns to authenticated;

-- Saves a town only if nobody has saved it since the version the player's device knows
-- (0 for none), so that two devices can't write over each other. Returns the new version, or
-- null if the account holds another one.
create function public.save_town(p_city text, p_town jsonb, p_rev bigint) returns bigint
language plpgsql security invoker set search_path = '' as $$
declare
  saved bigint;
begin
  if p_rev = 0 then
    insert into public.towns (city, town) values (p_city, p_town)
    on conflict (user_id, city) do nothing
    returning rev into saved;
  else
    update public.towns set town = p_town, rev = rev + 1, saved_at = now()
    where user_id = (select auth.uid()) and city = p_city and rev = p_rev
    returning rev into saved;
  end if;
  return saved;
end $$;

-- Deletes the account of whoever calls it, and their towns with it.
create function public.delete_account() returns void
language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;

revoke execute on function public.save_town(text, jsonb, bigint) from public, anon;
revoke execute on function public.delete_account() from public, anon;
grant execute on function public.save_town(text, jsonb, bigint) to authenticated;
grant execute on function public.delete_account() to authenticated;
