# Acciones que dependen de mí

Esta guía no contiene valores secretos. No pegues tokens ni contraseñas en este cuaderno, en el repo de la app ni en el chat. Usa un gestor de contraseñas.

## 1. Antes de crear servicios

1. El dataset elegido es `meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`. Has confirmado que son datos inventados y que tienes permiso para subirlos a Supabase y usarlos con servicios externos. No has indicado una licencia formal.
2. Elige el patrón y la regla antes de añadir la decisión “Mi agente programado” a `decisiones.md`. La propuesta anterior que comparaba CPA/ROAS entre días no es “lo que cambia fuera”: ese patrón necesita un dato de una fuente externa. “El caso del día” sí encaja con los datos actuales; vuelve a comprobar sus cifras cuando la tabla esté en Supabase.

## 2. Cuenta y proyecto de Supabase

1. El proyecto existe, está Healthy y figura en Frankfurt. En Table Editor se comprobó que la tabla se llama `public.meta_ads_inmobiliaria` y tiene 360 registros.
2. Sus primeros seis encabezados visibles son `fecha`, `campana_id`, `campana_nombre`, `conjunto_anuncios_id`, `estrategia_puja` y `segmentacion`. Falta revisar el resto y confirmar que las columnas coinciden con el CSV diario.
3. Revisa la clave primaria y RLS antes de permitir lecturas desde la web o el agente. No renombres ni cambies políticas hasta comprobar si otras piezas ya usan la tabla.
4. Si conectas el MCP de Supabase, autentícalo limitado a este proyecto y en `read_only=true`. No compartas claves ni cadenas de conexión.
5. La URL pública del proyecto quedó anotada en `urls.md`. No uses la clave secreta ni `service_role` en la web o el MCP de consulta.

## 3. Publicaciones de la web y de la API

1. En Vercel, importa el repo `mateo3367/App-Meta-Ads`, configura `web` como Root Directory y publica. Comprueba la página y apunta la URL en `urls.md`.
2. En Render, crea un servicio desde el repo de la app, rama `main`. La API está en `api/main.py`, sus dependencias en `api/requirements.txt` y el modelo en `modelo/modelo.joblib`; no uses automáticamente las instrucciones de Render de la guía si el layout no coincide.
3. Comprueba `/health` y `/docs` en la URL publicada. Configura CORS con el origen exacto de Vercel, no con `*`, y registra la URL en `urls.md`.
4. La API espera `{"status":"ok"}` en `/health` según el código actual. El ejemplo del curso espera `{"ok":true}`; hay que resolver esa diferencia antes de declarar el hito completo.

## 4. Preparación del aviso programado

Haz estos pasos solo después de confirmar el proyecto Supabase y elegir el aviso:

1. En Telegram, abre `@BotFather`, crea un bot con `/newbot`, y guarda su token en tu gestor de contraseñas.
2. Abre tu bot, pulsa **Iniciar** y envíale un mensaje. Obtén tu `chat_id` con el método de la guía de sesión 5 y guárdalo junto al token. La dirección de consulta lleva el token: no la captures ni la pegues en un chat.
3. En Google AI Studio, crea una clave de Gemini y guárdala en tu gestor.
4. Genera un `AGENTE_TOKEN` aleatorio en tu equipo (la guía del curso usa `secrets.token_urlsafe(32)`) y guárdalo en tu gestor. No lo compartas conmigo.
5. En Supabase, habilita `pg_cron` y `pg_net` desde Database → Extensions; verifica en SQL Editor que las dos extensiones aparecen activas.
6. Publica la Edge Function solo después de que su código esté listo. Añade desde el panel de Supabase los secretos `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GEMINI_API_KEY` y `AGENTE_TOKEN`. No los escribas en SQL, archivos ni repositorios.
7. Guarda el mismo `AGENTE_TOKEN` en Supabase Vault con el nombre `agente_token`, para que el trabajo programado pueda llamar a la función.
8. Prueba primero la función manualmente: sin token debe responder 401; con token en el panel o en tu terminal debe poder ejecutarse en modo de prueba sin enviar. No programes el trabajo si la llamada sin token no devuelve 401.
9. Programa un solo trabajo, revisa `cron.job` y espera a la hora real para verificar que el aviso llega a tu chat. No lo des por terminado solo porque exista el código.

## 5. Hora de Madrid y cron UTC

La hora y regla del aviso aún no están elegidas. Como referencia, si eliges las **09:00 de Madrid**, el cron es `0 8 * * *` en invierno (UTC+1) y `0 7 * * *` en verano (UTC+2). `pg_cron` usa UTC; un cron fijo no cambia automáticamente al cambiar la hora en España. Ajusta el trabajo en el cambio estacional o el aviso se moverá una hora.

## Guías del curso

- Sesión 2: `../curso/sesion-02/tu-app-con-datos.md`
- Sesión 3: `../curso/sesion-03/tu-modelo-como-api.md`
- Sesión 4: `../curso/sesion-04/tu-mcp.md`
- Sesión 5: `../curso/sesion-05/tu-agente-programado.md`
