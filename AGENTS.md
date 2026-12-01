# App Meta Ads

## Idea

Con 90 días de datos simulados de 4 campañas de Meta Ads de una inmobiliaria quiero predecir el CPA y el ROAS estimado del día siguiente de cada campaña para que el gestor de campañas vea cómo van sus KPIs y reciba recomendaciones para mejorarlas.

## Datos

- Fuente: datos simulados, autorizados por el docente. Sin datos personales.
- Licencia: sin licencia formal; uso para el proyecto del curso.
- Archivo: `datos/meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`, 360 filas, 19 columnas, del 28/08/2026 al 25/11/2026.
- Lo que quiero predecir: CPA (`importe_gastado_eur / conversiones_leads`) y ROAS estimado (`valor_conversion_eur / importe_gastado_eur`) del día siguiente, por campaña.
- `valor_conversion_eur` es una estimación, no ingresos reales.

## Estructura

- `web/`: página en HTML estático; URL actual: `https://app-meta-ads-sigma.vercel.app/`.
- `datos/`: el CSV de campañas.
- `modelo/`: modelo y API (FastAPI). `pistas.py` prepara las columnas, `entrenar.py` entrena (`.venv/bin/python entrenar.py`), `main.py` es la API (`/health`, `/info`, `/predict`). Entorno: `modelo/.venv` con Python 3.13.5; versiones en `requirements.txt`.
- `scripts/`: scripts de apoyo; `resumen_datos.py` calcula las cifras de la web.
- `sql/`: SQL para ejecutar en Supabase (SQL Editor), numerado en orden: `00_corregir_tabla.sql`, `01_seguridad.sql`... Cada archivo se ejecuta una vez y se apunta en `estado.yaml` del cuaderno.
- `supabase/`: configuración y Edge Functions de Supabase; pendiente.
- `.env.example`: nombres de las variables de entorno. Los valores van en `.env`, que no se sube.
- El MCP y el agente están pendientes de integrar aquí.
- Las decisiones, la bitácora y las URLs viven en el cuaderno, no en este repositorio.

## Reglas

- Habla en español y no inventes datos, resultados, licencias ni URLs.
- Calcula las cifras con código y enseña el resultado antes de publicarlo.
- Explica el plan antes de cambiar archivos y haz cambios pequeños.
- No guardes claves, contraseñas ni tokens en el repositorio.
