\set ON_ERROR_STOP 1
-- 5 personas + 1 menor (debe fallar)
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-00000000000'||i)::uuid, 'u'||i||'@x.io',
  json_build_object('display_name','U'||i,'country',(array['ES','MX','JP','FR','BR'])[i],'lang','es','is_adult',true)::jsonb from generate_series(1,5) i;
do $$ begin
  insert into auth.users (email, raw_user_meta_data) values ('kid@x.io', '{"display_name":"K","country":"ES","is_adult":false}');
  raise exception 'MENOR ACEPTADO';
exception when others then if sqlerrm = 'MENOR ACEPTADO' then raise; end if; raise notice 'ok: menor rechazado (%)', sqlerrm; end $$;
update public.profiles set role='moderator' where id='00000000-0000-0000-0000-000000000005';
select count(*) as perfiles from public.profiles;

-- Cada persona crea su regalo como usuario autenticado
create or replace function pg_temp.as_user(n int) returns void language plpgsql as $$
begin perform set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000'||n, false); end $$;
set role authenticated;
do $$ declare i int; g uuid; begin
  for i in 1..4 loop
    perform pg_temp.as_user(i);
    insert into public.gifts (round_id, category, title, body, consent_at) values ('navidad-2026','story','Regalo '||i,'Texto '||i, now()) returning id into g;
    insert into public.gift_media (gift_id, kind, path, mime, bytes) values (g,'photo', auth.uid()||'/'||g||'/photo-0.jpeg','image/jpeg',1000);
    insert into storage.objects (bucket_id, name) values ('gifts', auth.uid()||'/'||g||'/photo-0.jpeg');
    perform public.submit_gift(g);
  end loop;
end $$;

-- Seguridad: no puedo crear un regalo ya aprobado, ni cambiar mi rol, ni ver regalos ajenos
select pg_temp.as_user(1);
do $$ begin insert into public.gifts (round_id, category, title, consent_at, status) values ('navidad-2026','story','x',now(),'approved'); raise exception 'FALLO';
exception when others then if sqlerrm='FALLO' then raise; end if; raise notice 'ok: no se puede insertar aprobado'; end $$;
do $$ begin update public.profiles set role='moderator' where id=auth.uid(); raise exception 'FALLO';
exception when others then if sqlerrm='FALLO' then raise; end if; raise notice 'ok: rol protegido (%)', sqlerrm; end $$;
update public.profiles set show_country=false where id=auth.uid();
select count(*) as regalos_visibles_para_u1 from public.gifts;            -- 1
select count(*) as objetos_visibles_para_u1 from storage.objects;         -- 1
do $$ begin perform public.close_round('navidad-2026'); raise exception 'FALLO';
exception when others then if sqlerrm='FALLO' then raise; end if; raise notice 'ok: usuario no puede sortear'; end $$;
select (public.my_gift())->>'status' as estado_u1;                         -- pending_review

-- Moderación: u5 aprueba 3, rechaza... aprueba los 4
select pg_temp.as_user(5);
select count(*) as cola from public.moderation_queue();
select public.moderate_gift(id, true) from public.moderation_queue();
select pg_temp.as_user(2);
do $$ begin perform public.moderate_gift((select id from public.gifts limit 1), true); raise exception 'FALLO';
exception when others then if sqlerrm='FALLO' then raise; end if; raise notice 'ok: no moderador no modera'; end $$;
select public.public_stats();

-- Sorteo (servidor)
reset role;
select public.close_round('navidad-2026');
select count(*) n, count(distinct recipient) dest, count(distinct gift_id) regalos,
       bool_and(g.author <> e.recipient) nadie_recibe_el_suyo
from public.exchanges e join public.gifts g on g.id = e.gift_id;
-- sin intercambios mutuos
select count(*) as mutuos from public.exchanges a join public.gifts ga on ga.id=a.gift_id
  join public.exchanges b on b.recipient = ga.author join public.gifts gb on gb.id=b.gift_id where gb.author = a.recipient;

-- Lo que ve el destinatario de u1 (que ocultó su país): sin correo ni país
select pg_temp.as_user((select substr(e.recipient::text, 36)::int from public.exchanges e join public.gifts g on g.id=e.gift_id where g.author='00000000-0000-0000-0000-000000000001'));
set role authenticated;
select r->>'from_name' de, r->>'from_country' pais, r::text like '%@%' as filtra_correo from json_array_elements(public.my_received()) r;
select count(*) as objetos_visibles_destinatario from storage.objects;    -- el suyo + el recibido = 2
select public.toggle_save((json_array_elements(public.my_received())->>'exchange_id')::uuid) as guardado;
select public.thank_gift((json_array_elements(public.my_received())->>'exchange_id')::uuid, 'gracias');
select pg_temp.as_user(1); select (public.my_gift())->>'thanks_count' as gracias_u1, (public.my_gift())->>'status' estado_u1;
-- u1 no puede reportar un regalo que no recibió... sí recibió uno; reporta
select public.report_gift((json_array_elements(public.my_received())->>'gift_id')::uuid, 'r2', 'tiene un teléfono');
select json_array_length(public.my_received()) as recibidos_tras_reportar;  -- 0

-- Ronda 2 con un solo participante: pasa a la siguiente
reset role;
insert into public.rounds (id, name, closes_at) values ('enero-2027','Enero 2027','2027-01-31');
select pg_temp.as_user(5); set role authenticated;
insert into public.gifts (round_id, category, title, body, consent_at) values ('enero-2027','hope','Solo','x',now());
select public.submit_gift(id) from public.gifts where author=auth.uid() and status='draft';
select public.moderate_gift(id, true) from public.moderation_queue();
reset role; select public.close_round('enero-2027');
select status from public.gifts where round_id='enero-2027';
