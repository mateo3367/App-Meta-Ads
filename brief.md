# Brief del proyecto

## Problema y objetivo

Quiero analizar campañas de paid media y estimar, por campaña, el CPA por lead y un ROAS proxy para el día siguiente. El ROAS se calcula con el valor estimado de conversión; no representa ingresos reales.

## Usuario

El usuario y quién más podrá entrar a la app están pendientes de concretar.

## Alcance actual

- La web permite cargar un CSV local y comparar métricas de campañas en el navegador.
- Hay modelos locales para estimar CPA por lead y ROAS proxy del día siguiente.
- Hay una API FastAPI local para consultar esas predicciones.
- Hay un servidor MCP local que consulta el CSV y permite comparar campañas y simular presupuestos.
- El agente programado que enviará avisos por Telegram está pendiente.

## Fuera de alcance o pendiente

- No está comprobado que la web esté publicada en Vercel.
- Existe un proyecto de Supabase. En Table Editor se verificó la tabla `meta_ads_inmobiliaria` con 360 registros; la app con login sigue pendiente.
- La API y el MCP no tienen una URL pública documentada.
- No se ha elegido el aviso programado ni están definidos sus límites.
- El perfil de usuario y el criterio de éxito del producto están por decidir.

## Criterio de éxito

En la evaluación local registrada en `decisiones.md`, los dos modelos mejoran el MAE frente a la referencia de la media. Es una evaluación preliminar con división aleatoria, no valida todavía el rendimiento futuro. El criterio de éxito del producto queda por definir.

## Restricciones

- El valor de conversión es un proxy, no ingresos reales.
- El CSV utilizado por los modelos permanece fuera del repositorio de la app.
- El dataset elegido es `meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`. El usuario confirma que son datos inventados y que tiene permiso para subirlos a Supabase y usarlos con servicios externos; no indicó una licencia formal.
- No guardar claves, contraseñas ni tokens en el cuaderno ni en el repositorio de la app.
- No enviar avisos a nadie salvo al chat personal de Telegram que se configure.

## Hitos del módulo

| Sesión | Hito | Situación observada el 30/11/2026 |
|---|---|---|
| 1 · 23/11/2026 | Idea y web en Vercel | Hay repo de app y web local; idea aprobada y URL de Vercel sin confirmar. |
| 2 · 24/11/2026 | Datos en Supabase y app con login | Pendiente de documentar y comprobar. |
| 3 · 25/11/2026 | Modelo como API en Render | Modelo y API locales; publicación en Render sin confirmar. |
| 4 · 26/11/2026 | Servidor MCP | Hay MCP local; falta el hito publicado y protegido del curso. |
| 5 · 30/11/2026 | Agente programado por Telegram | Pendiente de elegir el aviso y construirlo. |
| 6 · 01/12/2026 | El agente usa el MCP | Pendiente. |
| 7 · 02/12/2026 | Claves, permisos y pruebas | Pendiente. |
| 8 · 03/12/2026 | Autoevaluación | Pendiente. |
| 9 · 09/12/2026 | Presentación | Pendiente. |
