-- 04 · Vista que lee el agente programado (sesión 5)
-- Pégalo entero en el SQL Editor de Supabase y pulsa Run. Solo lectura: no cambia ni borra datos.
--
-- Una fila por campaña y día ya publicado (vista de 03_cola_publicacion.sql), con lo que pide /predict:
--   - historial: los 7 días de la campaña que acaban ese día, con las columnas de /predict;
--   - evento_manana: el evento previsto del día siguiente (el del calendario de la campaña;
--     si no hay día siguiente en los datos, el de hoy);
--   - cpa_media_7d: gasto / leads de esos 7 días, igual que en el modelo (pistas.py).

create or replace view public.meta_ads_aviso_hoy
with (security_invoker = true) as
select
  p.fecha,
  p.campana_id,
  p.campana_nombre,
  p.evento_externo,
  p.publicado_en,
  coalesce(
    (select s.evento_externo from public.meta_ads_inmobiliaria s
      where s.campana_id = p.campana_id and s.fecha = p.fecha + 1),
    p.evento_externo
  ) as evento_manana,
  (select round((sum(h.importe_gastado_eur) / nullif(sum(h.conversiones_leads), 0))::numeric, 2)
     from public.meta_ads_inmobiliaria h
    where h.campana_id = p.campana_id and h.fecha between p.fecha - 6 and p.fecha
  ) as cpa_media_7d,
  (select json_agg(json_build_object(
            'fecha', h.fecha,
            'evento_externo', h.evento_externo,
            'importe_gastado_eur', h.importe_gastado_eur,
            'impresiones', h.impresiones,
            'clics_enlace', h.clics_enlace,
            'conversiones_leads', h.conversiones_leads,
            'valor_conversion_eur', h.valor_conversion_eur
          ) order by h.fecha)
     from public.meta_ads_inmobiliaria h
    where h.campana_id = p.campana_id and h.fecha between p.fecha - 6 and p.fecha
  ) as historial
from public.meta_ads_inmobiliaria_publicados p;

grant select on public.meta_ads_aviso_hoy to anon, authenticated;

-- Comprobación: hoy (01/12/2026) tiene que dar 4 filas del 08/11/2026, con 7 días de historial cada una
select fecha, campana_id, evento_manana, cpa_media_7d, json_array_length(historial) as dias_historial
from public.meta_ads_aviso_hoy
where publicado_en > now() - interval '24 hours'
order by campana_id;
