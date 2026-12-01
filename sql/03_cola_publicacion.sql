-- 03 · Cola de publicación para el agente programado (sesión 5)
-- Pégalo entero en el SQL Editor de Supabase y pulsa Run.
--
-- Los 18 días del examen del modelo (08/11/2026 a 25/11/2026, 72 filas) se publican de uno en uno,
-- cada día a las 07:00 de Madrid, desde el 01/12/2026 hasta el 18/12/2026. El modelo no los vio al
-- entrenar: no hay fuga de datos. Todo lo anterior queda publicado desde hace tiempo.

-- 1. La columna de llegada
alter table public.meta_ads_inmobiliaria add column if not exists publicado_en timestamptz;

-- 2. La cola: un día de datos (4 filas) por día real, a las 07:00 de Madrid
update public.meta_ads_inmobiliaria
set publicado_en = (timestamp '2026-12-01 07:00' at time zone 'Europe/Madrid')
                   + (fecha - date '2026-11-08') * interval '1 day'
where fecha >= date '2026-11-08';

-- 3. Todo lo demás, publicado hace tiempo
update public.meta_ads_inmobiliaria
set publicado_en = now() - interval '60 days'
where fecha < date '2026-11-08';

-- 4. La vista que lee el agente: solo lo ya publicado (respeta la RLS de la tabla)
create or replace view public.meta_ads_inmobiliaria_publicados with (security_invoker = true) as
  select * from public.meta_ads_inmobiliaria where publicado_en <= now();
grant select on public.meta_ads_inmobiliaria_publicados to anon, authenticated;

-- 5. Comprobación: tiene que dar 4 filas por día, del 01/12 al 18/12 (hora de Madrid)
select (publicado_en at time zone 'Europe/Madrid')::date as se_publica, min(fecha) as dia_de_datos, count(*) as filas
from public.meta_ads_inmobiliaria
where fecha >= date '2026-11-08'
group by 1 order by 1;
