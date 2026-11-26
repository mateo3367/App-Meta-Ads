# Decisiones

Una entrada por decisión, la más reciente arriba. Apunta lo que costaría deshacer y lo que te preguntarán en la presentación.

## 26/11/2026: Estimo CPA por lead y ROAS proxy del día siguiente

- **Qué predigo:** CPA del día siguiente (`gasto / leads`) y ROAS estimado del día siguiente (`valor_conversion_eur / gasto`), calculados por campaña.
- **Con qué:** Datos del día actual: identificador y atributos de campaña, estrategia de puja, segmentación, anuncio, formato creativo, objetivo, gasto, impresiones, alcance, clics, visitas, aperturas de formulario, solicitudes de visita o llamada, leads y valor estimado de conversión; además del día de la semana objetivo.
- **Qué modelo:** Un `RandomForestRegressor` por métrica, cada uno dentro de un `Pipeline` con imputación, escalado numérico y codificación categórica. Separación: 80 % entrenamiento y 20 % prueba, con `random_state=42`.
- **Cifras:** CPA: MAE del modelo 1,13 EUR/lead frente a 4,11 EUR/lead de la referencia de media. ROAS estimado: MAE del modelo 1,50 frente a 7,11 de la referencia de media.
- **Por qué me quedo con estos:** En esta prueba local, ambos reducen el error medio absoluto respecto a la predicción ingenua.
- **Nota:** `valor_conversion_eur` es una estimación/proxy, no ingresos reales; por eso el resultado se llama ROAS estimado y no demuestra retorno financiero real. La prueba usa división aleatoria, así que las métricas son preliminares y habrá que validar con fechas posteriores antes de confiar en su rendimiento futuro. Los pipelines siguen siendo locales y el CSV no se sube.
