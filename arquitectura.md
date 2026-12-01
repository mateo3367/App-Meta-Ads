# Arquitectura del proyecto

## Flujo previsto

El navegador usa la web estática de campañas. La integración de datos, el modelo, la API, el MCP protegido y el agente programado se deben comprobar en este repositorio antes de darlos por parte del flujo vigente.

| Pieza | Tecnología y ubicación | Estado comprobable |
|---|---|---|
| Web | HTML, CSS y JavaScript en `web/` de [mateo3367/App-Meta-Ads](https://github.com/mateo3367/App-Meta-Ads) | La URL `https://app-meta-ads-sigma.vercel.app/` responde. Falta confirmar en Vercel que el proyecto está conectado a este repositorio. |
| Datos | Fuente pendiente; proyecto Supabase documentado en `urls.md` | La tabla existente no se modificó en esta limpieza. Antes de reutilizarla, faltan comprobar su contenido, esquema completo y RLS. |
| App con login | No se encontró integración de Supabase en la web | Pendiente. |
| Modelo | Pendiente de integrar o comprobar en este repositorio | No se ha confirmado un modelo en el repositorio de trabajo vigente. |
| API del modelo | Pendiente de integrar o comprobar en este repositorio | No se ha confirmado una API aquí ni una URL de Render. |
| MCP | Pendiente de integrar o comprobar en este repositorio | No se ha confirmado un MCP aquí ni una URL publicada. |
| Agente programado | Por definir; la guía del curso usa una Supabase Edge Function y `pg_cron`/`pg_net` | No se encontró implementación ni programación activa. El patrón y la regla del aviso no están elegidos. |

## Modelo y datos

La selección de datos, la variable objetivo, el modelo y su evaluación quedan pendientes. No se conservan aquí las métricas del prototipo anterior.

## Seguridad y permisos previstos

- El MCP de Supabase, si se conecta, debe limitarse al proyecto y al modo de solo lectura.
- La app puede usar solo la clave publicable de Supabase, protegida por RLS; nunca una clave secreta o `service_role`.
- Los secretos del agente deben introducirse directamente en los paneles de Supabase y en un gestor de contraseñas, nunca en archivos, commits o chats.
- La función programada no debe escribir ni borrar datos y solo puede enviar al chat personal configurado.
