-- Base de datos de Kcocino. En Supabase: SQL Editor > pega todo esto > Run. Se puede ejecutar más de una vez.
create table if not exists public.datos (
  usuario uuid not null default auth.uid() references auth.users (id) on delete cascade,
  clave text not null check (clave in ('misIng', 'despensa', 'prefs', 'favs', 'menu', 'historial', 'misRecetas')),
  t bigint not null,
  v text not null check (length(v) <= 1000000),
  primary key (usuario, clave)
);

-- Cada persona ve y cambia solo lo suyo.
alter table public.datos enable row level security;
drop policy if exists "solo lo mio" on public.datos;
create policy "solo lo mio" on public.datos for all to authenticated
  using ((select auth.uid()) = usuario) with check ((select auth.uid()) = usuario);
revoke all on public.datos from anon, authenticated;
grant select, insert, update, delete on public.datos to authenticated;

-- "Eliminar mi cuenta": borra a quien la llama y, con ella, todos sus datos.
create or replace function public.borrar_cuenta() returns void
  language sql security definer set search_path = '' as
$$ delete from auth.users where id = (select auth.uid()); $$;
revoke all on function public.borrar_cuenta() from public, anon;
grant execute on function public.borrar_cuenta() to authenticated;
