# TODO

- [ ] Elegir una fuente de datos y revisar el contenido, esquema y RLS de `public.meta_ads_inmobiliaria` antes de decidir si se reutiliza.
- [ ] Añadir Supabase y login a la web; probar lectura y acceso con usuario.
- [ ] Confirmar que el proyecto de Vercel está conectado a este repositorio; la página responde y la URL está en `urls.md`.
- [ ] Definir qué variable se quiere predecir y cómo se comprobará el modelo.
- [ ] Publicar la API integrada en Render; probar `/health` y `/predict`, e integrar la URL en la web.
- [ ] Adaptar y publicar el MCP según la sesión 4 (`mcp==2.3.0`, `MCPServer`, herramienta de lectura y predicción, acceso protegido); conectar el agente y probarlo.
- [ ] Elegir el aviso programado y añadirlo a `decisiones.md` bajo “Mi agente programado”.
- [ ] Construir y desplegar la Edge Function; añadir sus secretos desde el panel, sin guardarlos en archivos.
- [ ] Programar `pg_cron`, verificar la protección 401 sin token y comprobar que el aviso real llega solo al chat propio.
- [ ] Completar las bitácoras de sesiones 1–5 con lo que realmente ocurrió; no rellenar experiencias por suposición.
