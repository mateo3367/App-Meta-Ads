-- 02_vista_kpis.sql
-- Vista con los KPIs diarios ya calculados (CPA, ROAS estimado y CTR) para el MCP.
-- security_invoker: la vista respeta la RLS de meta_ads_inmobiliaria (lectura pública).
-- Solo lectura: no cambia ni borra datos.
-- Se ejecuta UNA vez en Supabase: SQL Editor > New query > Run.

create or replace view public.kpis_campanas_diarios
with (security_invoker = true) as
select
  fecha,
  campana_id,
  campana_nombre,
  evento_externo,
  importe_gastado_eur                                                        as gasto_eur,
  impresiones,
  clics_enlace,
  conversiones_leads                                                         as leads,
  round((importe_gastado_eur / nullif(conversiones_leads, 0))::numeric, 2)  as cpa_eur,
  round((valor_conversion_eur / nullif(importe_gastado_eur, 0))::numeric, 2) as roas_estimado,
  round((100.0 * clics_enlace / nullif(impresiones, 0))::numeric, 2)         as ctr_pct
from public.meta_ads_inmobiliaria;

comment on view public.kpis_campanas_diarios is
  'KPIs diarios por campaña: CPA = gasto/leads, ROAS estimado = valor de conversión/gasto, CTR en %.';

grant select on public.kpis_campanas_diarios to anon, authenticated;

-- Comprobación: tiene que salir 360 | 7.05 (CPA global del periodo, en €/lead)
select count(*) as filas,
       round(sum(gasto_eur)::numeric / sum(leads), 2) as cpa_global
from public.kpis_campanas_diarios;
