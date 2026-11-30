# Arquitectura del proyecto

## Flujo previsto

El navegador usa la web estática de campañas. En el estado actual, el CSV se carga desde el equipo y se procesa en el navegador; la API local recibe solo las filas necesarias para predecir. Supabase, el despliegue de la API, el MCP protegido y el agente programado aún no están conectados como un flujo publicado.

| Pieza | Tecnología y ubicación | Estado comprobable |
|---|---|---|
| Web | HTML, CSS y JavaScript en `apps/App-Meta-Ads/web/`; repo `mateo3367/App-Meta-Ads` | Existe localmente. La URL de Vercel no está anotada ni comprobada. |
| Datos | CSV diario fuera del repositorio; proyecto Supabase documentado en `urls.md` | El modelo y el MCP leen un CSV local. En Table Editor se verificó `public.meta_ads_inmobiliaria`, con 360 registros y seis encabezados visibles: `fecha`, `campana_id`, `campana_nombre`, `conjunto_anuncios_id`, `estrategia_puja` y `segmentacion`. Falta comprobar las demás columnas, la correspondencia completa con el CSV y RLS. |
| App con login | No se encontró integración de Supabase en la web | Pendiente. |
| Modelo | scikit-learn en `apps/App-Meta-Ads/modelo/` | Dos modelos locales para CPA por lead y ROAS proxy del día siguiente. La evaluación es preliminar. |
| API del modelo | FastAPI en `apps/App-Meta-Ads/api/` | Implementada para ejecución local. `/health` devuelve `{"status":"ok"}` y `/predict` genera las dos estimaciones. URL de Render no confirmada. |
| MCP | Python en `apps/App-Meta-Ads/mcp/`, lee el CSV local | MCP local con `FastMCP` y `mcp==1.30.0`. No es el servicio protegido de la sesión 4, que requiere `MCPServer`, `mcp==2.3.0` y una ruta MCP protegida. |
| Agente programado | Por definir; la guía del curso usa una Supabase Edge Function y `pg_cron`/`pg_net` | No se encontró implementación ni programación activa. El patrón y la regla del aviso no están elegidos. |

## Modelo

La decisión registrada el 26/11/2026 estima por campaña el CPA del día siguiente (`gasto / leads`) y el ROAS proxy del día siguiente (`valor_conversion_eur / gasto`). La evaluación local usa una división aleatoria 80/20 y `random_state=42`; los MAE registrados son mejores que la referencia de la media, pero no son una validación temporal.

## Datos para el prototipo

El código del modelo y del MCP apunta a `meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`, fuera del repositorio; este es el dataset elegido para el proyecto. Sus columnas y el desfase entre este CSV y el XLSX descrito inicialmente están documentados en `datos.md`. El usuario confirma que son datos inventados y autoriza su uso externo; no indicó una licencia formal. La tabla `public.meta_ads_inmobiliaria` tiene 360 registros; falta verificar todas las columnas y que su contenido coincide con el CSV local.

## Seguridad y permisos previstos

- El MCP de Supabase, si se conecta, debe limitarse al proyecto y al modo de solo lectura.
- La app puede usar solo la clave publicable de Supabase, protegida por RLS; nunca una clave secreta o `service_role`.
- Los secretos del agente deben introducirse directamente en los paneles de Supabase y en un gestor de contraseñas, nunca en archivos, commits o chats.
- La función programada no debe escribir ni borrar datos y solo puede enviar al chat personal configurado.
