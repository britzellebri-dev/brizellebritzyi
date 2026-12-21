-- REGALA ALGO ESTA NAVIDAD — base de datos para Supabase
-- Pega este archivo en Supabase > SQL Editor y pulsa «Run».
-- Escrito para el MVP. NO se ha probado todavía contra un proyecto real: ver README.
--
-- Principios:
--  · Nadie lee datos de otra persona directamente. Lo que un destinatario ve de un
--    regalo sale de funciones (security definer) que solo devuelven lo necesario.
--  · El correo vive en auth.users y nunca se expone.
--  · El sorteo (close_round) solo lo ejecuta el servidor (service_role / pg_cron).

create extension if not exists pgcrypto with schema extensions;

-- ---------------------------------------------------------------- Perfiles
create table if not exists public.profiles (
  id            uuid primary key references auth.users(id) on delete cascade,
  display_name  text not null check (char_length(display_name) between 1 and 40),
  country       text not null check (country ~ '^[A-Z]{2}$'),
  lang          text not null default 'es' check (lang in ('es','en','pt','fr','it','de','ja','zh')),
  show_country  boolean not null default true,
  is_adult      boolean not null check (is_adult),           -- piloto: solo mayores de edad
  accepted_terms_at timestamptz not null default now(),
  role          text not null default 'member' check (role in ('member','moderator')),
  created_at    timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "perfil propio: leer" on public.profiles;
create policy "perfil propio: leer" on public.profiles for select using (id = auth.uid());
drop policy if exists "perfil propio: modificar" on public.profiles;
create policy "perfil propio: modificar" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());
-- Solo estas columnas se pueden cambiar desde la web (el rol y la edad, no)
revoke update on public.profiles from anon, authenticated;
grant update (display_name, country, lang, show_country) on public.profiles to authenticated;

-- Crea el perfil al registrarse (datos enviados en options.data de signUp)
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if coalesce((new.raw_user_meta_data->>'is_adult')::boolean, false) is not true then
    raise exception 'adult_required';
  end if;
  insert into public.profiles (id, display_name, country, lang, is_adult)
  values (new.id,
          left(coalesce(new.raw_user_meta_data->>'display_name', 'Anónimo'), 40),
          upper(coalesce(new.raw_user_meta_data->>'country', 'ES')),
          coalesce(new.raw_user_meta_data->>'lang', 'es'),
          true);
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute function public.handle_new_user();

-- ---------------------------------------------------------------- Rondas
create table if not exists public.rounds (
  id               text primary key,
  name             text not null,
  opens_at         timestamptz not null default now(),
  closes_at        timestamptz not null,
  min_participants int not null default 3 check (min_participants >= 3),
  status           text not null default 'open' check (status in ('open','closed')),
  closed_at        timestamptz
);
alter table public.rounds enable row level security;
drop policy if exists "rondas: lectura pública" on public.rounds;
create policy "rondas: lectura pública" on public.rounds for select using (true);

insert into public.rounds (id, name, closes_at) values
  ('navidad-2026', 'Navidad 2026', '2026-12-24 20:00:00+00')
on conflict (id) do nothing;

-- ---------------------------------------------------------------- Regalos
create table if not exists public.gifts (
  id           uuid primary key default gen_random_uuid(),
  author       uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  round_id     text not null references public.rounds(id),
  category     text not null check (category in ('story','photo','letter','experience','advice','video','audio','song','poem','drawing','recipe','childhood','country','hope','reflection')),
  title        text not null check (char_length(title) between 1 and 80),
  description  text check (char_length(description) <= 280),
  body         text check (char_length(body) <= 4000),
  note         text check (char_length(note) <= 200),
  lang         text,
  show_country boolean not null default true,
  consent_at   timestamptz not null,
  -- draft: subiendo archivos · pending_review: esperando moderación · approved: en la ronda
  -- matched: asignado · carried: pasa a la siguiente ronda · rejected: no aprobado
  status       text not null default 'draft' check (status in ('draft','pending_review','approved','matched','carried','rejected')),
  moderated_by uuid references public.profiles(id),
  moderated_at timestamptz,
  created_at   timestamptz not null default now()
);
create unique index if not exists gifts_one_active_per_round on public.gifts(author, round_id) where status not in ('rejected','draft');
alter table public.gifts enable row level security;
drop policy if exists "regalo propio: leer" on public.gifts;
create policy "regalo propio: leer" on public.gifts for select using (author = auth.uid());
drop policy if exists "regalo propio: crear" on public.gifts;
create policy "regalo propio: crear" on public.gifts for insert with check (author = auth.uid() and status = 'draft'
  and exists (select 1 from public.rounds r where r.id = round_id and r.status = 'open'));
-- No hay política de update/delete: el estado solo cambia mediante funciones.

create table if not exists public.gift_media (
  id       uuid primary key default gen_random_uuid(),
  gift_id  uuid not null references public.gifts(id) on delete cascade,
  kind     text not null check (kind in ('photo','video','audio')),
  path     text not null unique,
  mime     text not null,
  bytes    bigint not null check (bytes > 0 and bytes <= 62914560),
  created_at timestamptz not null default now()
);
alter table public.gift_media enable row level security;
drop policy if exists "archivos propios: leer" on public.gift_media;
create policy "archivos propios: leer" on public.gift_media for select using (exists (select 1 from public.gifts g where g.id = gift_id and g.author = auth.uid()));
-- Límite de archivos por regalo: 4 fotos, 1 video, 1 audio
create or replace function public.media_slot_free(p_gift uuid, p_kind text) returns boolean
language sql stable security definer set search_path = public as $$
  select (select count(*) from gift_media where gift_id = p_gift and kind = p_kind) < case when p_kind = 'photo' then 4 else 1 end $$;
drop policy if exists "archivos propios: crear" on public.gift_media;
create policy "archivos propios: crear" on public.gift_media for insert with check (
  exists (select 1 from public.gifts g where g.id = gift_id and g.author = auth.uid() and g.status = 'draft')
  and path like auth.uid()::text || '/' || gift_id::text || '/%'
  and public.media_slot_free(gift_id, kind));

-- ---------------------------------------------------------------- Intercambios
create table if not exists public.exchanges (
  id            uuid primary key default gen_random_uuid(),
  round_id      text not null references public.rounds(id),
  gift_id       uuid not null unique references public.gifts(id) on delete cascade,  -- cada regalo, una sola vez
  recipient     uuid not null references public.profiles(id) on delete cascade,
  created_at    timestamptz not null default now(),
  opened_at     timestamptz,
  saved         boolean not null default false,
  thanked_at    timestamptz,
  thank_message text check (char_length(thank_message) <= 300),
  hidden        boolean not null default false,
  unique (round_id, recipient)                                                       -- un regalo por persona y ronda
);
alter table public.exchanges enable row level security;
-- Sin políticas: se accede solo por funciones.

-- ---------------------------------------------------------------- Reportes
create table if not exists public.reports (
  id         uuid primary key default gen_random_uuid(),
  gift_id    uuid not null references public.gifts(id) on delete cascade,
  reporter   uuid not null references public.profiles(id) on delete cascade,
  reason     text not null check (reason in ('r1','r2','r3','r4','r5')),
  details    text check (char_length(details) <= 500),
  status     text not null default 'open' check (status in ('open','resolved')),
  created_at timestamptz not null default now(),
  unique (gift_id, reporter)
);
alter table public.reports enable row level security;

-- =============================================================== Funciones
create or replace function public.is_moderator() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = auth.uid() and role = 'moderator') $$;

create or replace function public.current_round() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('id', r.id, 'name', r.name, 'closes_at', r.closes_at, 'min_participants', r.min_participants,
         'status', r.status, 'participants', (select count(*) from gifts g where g.round_id = r.id and g.status in ('approved','matched')))
  from rounds r order by (r.status = 'open') desc, r.closes_at desc limit 1 $$;

-- Cierra el borrador: a revisión
create or replace function public.submit_gift(p_gift uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  -- Un borrador abandonado (subida interrumpida) no bloquea volver a intentarlo;
  -- al enviar se descartan los demás borradores de la misma persona.
  update gifts set status = 'pending_review' where id = p_gift and author = auth.uid() and status = 'draft';
  if not found then raise exception 'not_found'; end if;
  delete from gifts where author = auth.uid() and status = 'draft' and id <> p_gift;
end $$;

create or replace function public.my_gift() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('id', g.id, 'category', g.category, 'title', g.title, 'description', g.description, 'body', g.body,
    'note', g.note, 'lang', g.lang, 'status', g.status, 'round_id', g.round_id, 'created_at', g.created_at,
    'media', coalesce((select json_agg(json_build_object('kind', m.kind, 'path', m.path, 'type', m.mime)) from gift_media m where m.gift_id = g.id), '[]'),
    'thanks_count', (select count(*) from exchanges e where e.gift_id = g.id and e.thanked_at is not null))
  from gifts g where g.author = auth.uid() and g.status <> 'draft' order by g.created_at desc limit 1 $$;

-- Lo que el destinatario puede ver: nunca correo ni id de quien regala
create or replace function public.my_received() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object(
    'exchange_id', e.id, 'round_id', e.round_id, 'gift_id', g.id, 'category', g.category, 'title', g.title,
    'description', g.description, 'body', g.body, 'note', g.note, 'lang', g.lang,
    'from_name', p.display_name, 'from_country', case when g.show_country and p.show_country then p.country end,
    'opened', e.opened_at is not null, 'saved', e.saved, 'thanked', e.thanked_at is not null,
    'media', coalesce((select json_agg(json_build_object('kind', m.kind, 'path', m.path, 'type', m.mime)) from gift_media m where m.gift_id = g.id), '[]')
  ) order by e.created_at desc), '[]')
  from exchanges e join gifts g on g.id = e.gift_id join profiles p on p.id = g.author
  where e.recipient = auth.uid() and not e.hidden and g.status <> 'rejected' $$;

create or replace function public.mark_opened(p_exchange uuid) returns void
language sql security definer set search_path = public as $$
  update exchanges set opened_at = coalesce(opened_at, now()) where id = p_exchange and recipient = auth.uid() $$;
create or replace function public.thank_gift(p_exchange uuid, p_message text) returns void
language sql security definer set search_path = public as $$
  update exchanges set thanked_at = now(), thank_message = left(p_message, 300)
  where id = p_exchange and recipient = auth.uid() and thanked_at is null $$;
create or replace function public.toggle_save(p_exchange uuid) returns boolean
language sql security definer set search_path = public as $$
  update exchanges set saved = not saved where id = p_exchange and recipient = auth.uid() returning saved $$;

-- Reportar: oculta el regalo para quien reporta; con 3 reportes vuelve a revisión
create or replace function public.report_gift(p_gift uuid, p_reason text, p_details text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from exchanges where gift_id = p_gift and recipient = auth.uid()) then raise exception 'not_allowed'; end if;
  insert into reports (gift_id, reporter, reason, details) values (p_gift, auth.uid(), p_reason, left(p_details, 500))
  on conflict (gift_id, reporter) do nothing;
  update exchanges set hidden = true where gift_id = p_gift and recipient = auth.uid();
  if (select count(*) from reports where gift_id = p_gift and status = 'open') >= 3 then
    update gifts set status = 'rejected', moderated_at = now() where id = p_gift;
  end if;
end $$;

-- Moderación (perfiles con role = 'moderator')
create or replace function public.moderation_queue() returns setof public.gifts
language sql stable security definer set search_path = public as $$
  select * from gifts where is_moderator() and status = 'pending_review' order by created_at $$;
create or replace function public.moderate_gift(p_gift uuid, p_approve boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_moderator() then raise exception 'not_allowed'; end if;
  update gifts set status = case when p_approve then 'approved' else 'rejected' end, moderated_by = auth.uid(), moderated_at = now()
  where id = p_gift and status = 'pending_review';
end $$;

-- Contador y mapa de la portada: solo agregados, sin datos personales
create or replace function public.public_stats() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object(
    'gifts', (select count(*) from gifts where status in ('approved','matched','carried')),
    'countries', coalesce((select json_agg(distinct p.country) from gifts g join profiles p on p.id = g.author
                           where g.status in ('approved','matched','carried')), '[]')) $$;

-- Borrar cuenta (también borra regalos, archivos referenciados e intercambios en cascada)
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public, storage as $$
begin
  delete from storage.objects where bucket_id = 'gifts' and (storage.foldername(name))[1] = auth.uid()::text;
  delete from auth.users where id = auth.uid();
end $$;

-- ---------------------------------------------------------------- Sorteo
-- Misma lógica que js/exchange.js: un único ciclo aleatorio entre quienes tienen
-- un regalo aprobado (o arrastrado de rondas anteriores). Nadie recibe el suyo,
-- cada regalo va a una persona y cada persona recibe uno. Si no hay suficientes,
-- los regalos quedan «carried» y entran en la siguiente ronda.
create or replace function public.close_round(p_round text) returns json
language plpgsql security definer set search_path = public as $$
declare
  v_min int; v_n int; v_ids uuid[]; v_gifts uuid[]; i int;
begin
  select min_participants into v_min from rounds where id = p_round and status = 'open' for update;
  if not found then raise exception 'round_not_open'; end if;

  -- Un regalo por autor: el más antiguo aprobado o arrastrado
  select array_agg(author order by rnd), array_agg(id order by rnd), count(*)
    into v_ids, v_gifts, v_n
  from (select distinct on (author) id, author, random() as rnd from gifts
        where status in ('approved','carried') and (round_id = p_round or status = 'carried')
        order by author, created_at) s;

  if coalesce(v_n, 0) < v_min then
    update gifts set status = 'carried' where round_id = p_round and status = 'approved';
    update rounds set status = 'closed', closed_at = now() where id = p_round;
    return json_build_object('status', 'carried', 'participants', coalesce(v_n, 0));
  end if;

  for i in 1..v_n loop
    insert into exchanges (round_id, gift_id, recipient)
    values (p_round, v_gifts[i], v_ids[(i % v_n) + 1]);   -- el regalo de i va a i+1 (ciclo)
  end loop;
  update gifts set status = 'matched', round_id = p_round where id = any(v_gifts);
  update rounds set status = 'closed', closed_at = now() where id = p_round;
  return json_build_object('status', 'assigned', 'participants', v_n);
end $$;
revoke execute on function public.close_round(text) from public, anon, authenticated;

-- Para ejecutarlo automáticamente al llegar closes_at (activa pg_cron en Database > Extensions):
-- select cron.schedule('cerrar-rondas', '*/10 * * * *', $$
--   select public.close_round(id) from public.rounds where status = 'open' and closes_at <= now();
-- $$);

-- ---------------------------------------------------------------- Storage
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('gifts', 'gifts', false, 62914560,
        array['image/jpeg','image/png','image/webp','video/mp4','video/webm','video/quicktime','audio/webm','audio/ogg','audio/mpeg','audio/mp4','audio/wav','audio/x-m4a'])
on conflict (id) do nothing;

drop policy if exists "archivos: subir a mi carpeta" on storage.objects;
create policy "archivos: subir a mi carpeta" on storage.objects for insert to authenticated
  with check (bucket_id = 'gifts' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "archivos: leer los míos" on storage.objects;
create policy "archivos: leer los míos" on storage.objects for select to authenticated
  using (bucket_id = 'gifts' and (storage.foldername(name))[1] = auth.uid()::text);
-- Las tablas de intercambio no son legibles por el usuario, así que la comprobación va en una función
create or replace function public.received_media(p_path text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from gift_media m join exchanges e on e.gift_id = m.gift_id join gifts g on g.id = m.gift_id
                 where m.path = p_path and e.recipient = auth.uid() and not e.hidden and g.status <> 'rejected') $$;
drop policy if exists "archivos: leer los que recibí" on storage.objects;
create policy "archivos: leer los que recibí" on storage.objects for select to authenticated
  using (bucket_id = 'gifts' and public.received_media(name));
drop policy if exists "archivos: moderación" on storage.objects;
create policy "archivos: moderación" on storage.objects for select to authenticated
  using (bucket_id = 'gifts' and public.is_moderator());
