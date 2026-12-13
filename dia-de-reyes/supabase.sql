-- Buzón de Reyes · Tambor Media
-- Pega este archivo en Supabase > SQL Editor y pulsa «Run».
-- Las tablas no tienen políticas de acceso: nadie puede leerlas directamente.
-- Todo pasa por estas funciones, que cierran el contenido hasta el 6 de enero
-- en el servidor (no solo en la página).

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.buzones (
  id          text primary key,
  nombre      text not null check (char_length(nombre) between 1 and 40),
  llave_hash  text not null,
  creado      timestamptz not null default now()
);

create table if not exists public.regalos (
  id                bigserial primary key,
  buzon             text not null references public.buzones(id) on delete cascade,
  de                text not null check (char_length(de) between 1 and 40),
  texto             text not null check (char_length(texto) between 1 and 600),
  imagen            text check (imagen is null or (imagen like 'data:image/%' and char_length(imagen) < 450000)),
  donativo_causa    text check (donativo_causa is null or char_length(donativo_causa) <= 80),
  donativo_importe  numeric(10,2) check (donativo_importe is null or donativo_importe > 0),
  donativo_enlace   text check (donativo_enlace is null or donativo_enlace like 'https://%'),
  creado            timestamptz not null default now()
);
create index if not exists regalos_buzon_idx on public.regalos(buzon);

alter table public.buzones enable row level security;
alter table public.regalos enable row level security;

-- Fecha de apertura: 6 de enero de 2027, 00:00 hora peninsular.
create or replace function public.fecha_apertura() returns timestamptz
language sql immutable as $$ select timestamptz '2027-01-06 00:00:00+01' $$;

-- Crea un buzón y devuelve su id público y la llave privada (solo se muestra una vez).
create or replace function public.crear_buzon(p_nombre text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare v_id text; v_llave text;
begin
  if p_nombre is null or char_length(trim(p_nombre)) = 0 then raise exception 'nombre'; end if;
  v_id := encode(gen_random_bytes(5), 'hex');
  v_llave := encode(gen_random_bytes(12), 'hex');
  insert into buzones(id, nombre, llave_hash) values (v_id, left(trim(p_nombre), 40), crypt(v_llave, gen_salt('bf')));
  return json_build_object('id', v_id, 'llave', v_llave);
end $$;

-- Datos públicos del buzón: nombre y número de regalos. Nunca el contenido.
create or replace function public.ver_buzon(p_id text) returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('nombre', b.nombre,
                           'total', (select count(*) from regalos r where r.buzon = b.id),
                           'apertura', fecha_apertura())
  from buzones b where b.id = p_id
$$;

-- Deja un regalo. Devuelve el nuevo total.
create or replace function public.dejar_regalo(
  p_buzon text, p_de text, p_texto text, p_imagen text,
  p_causa text, p_importe numeric, p_enlace text) returns int
language plpgsql security definer set search_path = public as $$
declare v_total int;
begin
  if not exists (select 1 from buzones where id = p_buzon) then raise exception 'buzon'; end if;
  insert into regalos(buzon, de, texto, imagen, donativo_causa, donativo_importe, donativo_enlace)
  values (p_buzon, left(trim(p_de), 40), left(trim(p_texto), 600), nullif(p_imagen, ''),
          nullif(trim(coalesce(p_causa, '')), ''), p_importe, nullif(trim(coalesce(p_enlace, '')), ''));
  select count(*) into v_total from regalos where buzon = p_buzon;
  return v_total;
end $$;

-- Abre los regalos: solo con la llave del buzón y a partir de la fecha de apertura.
create or replace function public.abrir_regalos(p_id text, p_llave text) returns json
language plpgsql stable security definer set search_path = public, extensions as $$
declare v_hash text;
begin
  select llave_hash into v_hash from buzones where id = p_id;
  if v_hash is null or crypt(coalesce(p_llave, ''), v_hash) <> v_hash then raise exception 'llave'; end if;
  if now() < fecha_apertura() then raise exception 'cerrado'; end if;
  return coalesce((select json_agg(json_build_object(
      'id', r.id, 'de', r.de, 'texto', r.texto, 'imagen', r.imagen,
      'donativo_causa', r.donativo_causa, 'donativo_importe', r.donativo_importe,
      'donativo_enlace', r.donativo_enlace) order by r.creado)
    from regalos r where r.buzon = p_id), '[]'::json);
end $$;

revoke all on public.buzones, public.regalos from anon, authenticated;
grant execute on function public.crear_buzon(text), public.ver_buzon(text),
  public.dejar_regalo(text, text, text, text, text, numeric, text),
  public.abrir_regalos(text, text) to anon, authenticated;
