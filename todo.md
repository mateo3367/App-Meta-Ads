# TODO

- [ ] Verificar las columnas restantes de `public.meta_ads_inmobiliaria` y que coinciden con el CSV diario; revisar si RLS está activa y qué políticas tiene.
- [ ] Añadir Supabase y login a la web; probar lectura y acceso con usuario.
- [ ] Publicar la web en Vercel y anotar su URL.
- [x] Entrenar localmente dos modelos: CPA por lead y ROAS proxy del día siguiente.
- [ ] Publicar la API en Render; probar `/health` y `/predict`, e integrar la URL en la web.
- [ ] Adaptar y publicar el MCP según la sesión 4 (`mcp==2.3.0`, `MCPServer`, herramienta de lectura y predicción, acceso protegido); conectar el agente y probarlo.
- [ ] Elegir el aviso programado y añadirlo a `decisiones.md` bajo “Mi agente programado”.
- [ ] Construir y desplegar la Edge Function; añadir sus secretos desde el panel, sin guardarlos en archivos.
- [ ] Programar `pg_cron`, verificar la protección 401 sin token y comprobar que el aviso real llega solo al chat propio.
- [ ] Completar las bitácoras de sesiones 1–5 con lo que realmente ocurrió; no rellenar experiencias por suposición.
