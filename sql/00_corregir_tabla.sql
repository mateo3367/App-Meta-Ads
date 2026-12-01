-- 00_corregir_tabla.sql
-- Corrige la tabla importada desde el CSV:
--   1. `fecha` pasa de texto a fecha (date), para poder ordenar y filtrar por días.
--   2. Se añade `id`, numerado solo, como clave primaria (el import no creó ninguna).
--   3. Una campaña solo puede tener una fila por día: (fecha, campana_id) es único.
-- No cambia ni borra datos. Se ejecuta UNA vez en Supabase: SQL Editor > New query > Run.

begin;

-- 1. Texto 'AAAA-MM-DD' -> date. Comprobado antes: las 360 fechas tienen ese formato.
alter table public.meta_ads_inmobiliaria
  alter column fecha type date using fecha::date;

-- 2. Clave primaria nueva. Postgres numera las filas que ya existen.
alter table public.meta_ads_inmobiliaria
  add column if not exists id bigint generated always as identity;

alter table public.meta_ads_inmobiliaria
  add constraint meta_ads_inmobiliaria_pkey primary key (id);

-- 3. Columnas obligatorias y una fila por campaña y día.
alter table public.meta_ads_inmobiliaria
  alter column fecha set not null,
  alter column campana_id set not null;

alter table public.meta_ads_inmobiliaria
  add constraint meta_ads_inmobiliaria_fecha_campana_key unique (fecha, campana_id);

commit;

-- Comprobación: tiene que salir 360 | 360 | 2026-08-28 | 2026-11-25
select count(*) as filas,
       count(distinct id) as ids,
       min(fecha) as desde,
       max(fecha) as hasta
from public.meta_ads_inmobiliaria;
