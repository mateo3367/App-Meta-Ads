# Mis datos

- **Fuente del dataset oficial:** Datos inventados, según lo confirmado por el usuario.
- **Permiso:** El usuario confirma que puede subirlos a Supabase y usarlos con servicios externos.
- **Licencia formal:** No indicada.
- **Archivo oficial:** [`meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`](../meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv), con 360 filas entre el 28/08/2026 y el 25/11/2026.
- **Lo que predigo:** CPA por lead y ROAS proxy del día siguiente, según `decisiones.md`.
- **Dónde están:** CSV fuera de los repositorios, junto al cuaderno.

## Archivo inicial descrito: XLSX agregado

El archivo [`Monarquia-Ads-Campañas-24-oct-2026---22-nov-2026.xlsx`](../Monarquia-Ads-Campañas-24-oct-2026---22-nov-2026.xlsx) se describió inicialmente con una hoja y una fila por campaña para el mismo periodo del informe. No se encontró junto al cuaderno durante la revisión del 30/11/2026.

| Columna | Qué es |
|---|---|
| Inicio del informe | Fecha de inicio del periodo |
| Fin del informe | Fecha de fin del periodo |
| Nombre de la campaña | Nombre de la campaña |
| Entrega de la campaña | Estado de entrega, por ejemplo, activa o inactiva |
| Configuración de atribución | Ventana de atribución del informe |
| Resultados | Número reportado para el tipo de resultado indicado |
| Indicador de resultado | Tipo de resultado, por ejemplo, lead, conversación iniciada o visita a página de destino |
| Costo por resultados | Coste reportado por resultado |
| Presupuesto del conjunto de anuncios | Presupuesto definido para el conjunto de anuncios |
| Tipo de presupuesto del conjunto de anuncios | Tipo de presupuesto, por ejemplo, diario |
| Monto gastado (USD) | Gasto de la campaña en dólares estadounidenses |
| Impresiones | Número de impresiones |
| Alcance | Alcance reportado |
| Finalización | Estado de finalización reportado |
| Resultados (iniciales) | Campo vacío en las 8 campañas |
| Indicador de resultados (iniciales) | Campo vacío en las 8 campañas |

## Problemas que he visto

- Las 8 filas tienen el mismo periodo de informe; este archivo no muestra una serie temporal diaria o semanal para aprender tendencias.
- No hay columnas de clics, ingresos ni ROAS, así que con este archivo no se puede calcular ROAS.
- El tipo de resultado cambia entre campañas (leads, conversaciones iniciadas y visitas a páginas de destino); el coste por resultado no representa necesariamente el mismo objetivo en todas.
- Una campaña no tiene valor en Resultados, Indicador de resultado ni Costo por resultados.
- Los dos campos de resultados iniciales están vacíos en todas las campañas.

## Dataset que usa el prototipo local

El modelo y el MCP locales apuntan a otro archivo: [`meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv`](../meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv), guardado fuera de los repositorios. Al revisarlo el 30/11/2026, tenía 360 filas, cuatro campañas y fechas del 28/08/2026 al 25/11/2026. El XLSX descrito arriba no se encontró junto al cuaderno durante esa revisión.

Este CSV contiene las columnas `fecha`, `campana_id`, `campana_nombre`, `conjunto_anuncios_id`, `estrategia_puja`, `segmentacion`, `anuncio_id`, `formato_creativo`, `objetivo_campana`, `importe_gastado_eur`, `impresiones`, `alcance`, `clics_enlace`, `visitas_landing`, `apertura_formulario_dossier`, `solicitud_visita_llamada`, `conversiones_leads`, `valor_conversion_eur` y `evento_externo`. El código espera una observación diaria por campaña para entrenar las predicciones del día siguiente.

He elegido este CSV como dataset oficial del proyecto y es el que usa el modelo local. He confirmado que son datos inventados y que tengo permiso para subirlos a Supabase y usarlos con servicios externos. No he indicado una licencia formal. El archivo no se ha copiado dentro de Git.

En Supabase, el Table Editor muestra la tabla `public.meta_ads_inmobiliaria` con 360 registros. En la vista observada se alcanzan a leer los encabezados `fecha`, `campana_id`, `campana_nombre`, `conjunto_anuncios_id`, `estrategia_puja` y `segmentacion`; faltan por verificar los demás encabezados y RLS.
