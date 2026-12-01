-- 01_seguridad.sql
-- Seguridad de la app (sesión 2):
--   1. Cualquiera puede LEER las campañas (los datos son simulados y se pueden publicar).
--      Nadie puede escribirlas desde la web.
--   2. Tabla notas_campana: cada usuario con login escribe notas sobre una campaña
--      y solo ve, crea, edita y borra las suyas.
-- Se ejecuta UNA vez en Supabase: SQL Editor > New query > Run.

begin;

-- 1. Lectura pública de las campañas -----------------------------------------
-- La RLS ya está activada; sin política nadie podía leer. Esta la abre solo para leer.
alter table public.meta_ads_inmobiliaria enable row level security;

create policy "Lectura pública de campañas"
  on public.meta_ads_inmobiliaria
  for select
  to anon, authenticated
  using (true);

-- 2. Notas por campaña ---------------------------------------------------------
-- campana_id es el código de la campaña (CMP_INM_01...). user_id se rellena solo
-- con el usuario que ha iniciado sesión.
create table if not exists public.notas_campana (
  id          bigint generated always as identity primary key,
  user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
  campana_id  text not null,
  nota        text not null check (char_length(nota) between 1 and 1000),
  creada_en   timestamptz not null default now()
);

create index if not exists notas_campana_user_campana_idx
  on public.notas_campana (user_id, campana_id);

alter table public.notas_campana enable row level security;

-- Cada usuario solo ve sus notas.
create policy "Ver mis notas"
  on public.notas_campana for select
  to authenticated
  using (user_id = (select auth.uid()));

-- Solo puede crear notas a su nombre.
create policy "Crear mis notas"
  on public.notas_campana for insert
  to authenticated
  with check (user_id = (select auth.uid()));

-- Solo puede editar sus notas, y no pasárselas a otro usuario.
create policy "Editar mis notas"
  on public.notas_campana for update
  to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

-- Solo puede borrar sus notas.
create policy "Borrar mis notas"
  on public.notas_campana for delete
  to authenticated
  using (user_id = (select auth.uid()));

-- 3. Permisos (grant) -----------------------------------------------------------
-- La RLS decide QUÉ filas; el grant decide QUÉ operaciones. Hacen falta los dos.
grant select on public.meta_ads_inmobiliaria to anon, authenticated;
revoke insert, update, delete on public.meta_ads_inmobiliaria from anon, authenticated;

grant select, insert, update, delete on public.notas_campana to authenticated;
revoke all on public.notas_campana from anon;

commit;

-- Comprobación: tiene que salir una fila por política (5 en total).
select tablename, policyname, cmd
from pg_policies
where schemaname = 'public'
order by tablename, cmd;
