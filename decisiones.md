# Decisiones

Una entrada por decisión, la más reciente arriba. Apunta lo que costaría deshacer y lo que te preguntarán en la presentación.

## 26/11/2026: Predigo leads del día siguiente con un Random Forest

- **Qué predigo:** `conversiones_leads_siguiente_dia`, calculada desplazando `conversiones_leads` un día dentro de cada campaña.
- **Con qué:** Identificador y atributos de campaña, estrategia de puja, segmentación, anuncio, formato creativo, objetivo, gasto, impresiones, alcance, clics, visitas, aperturas de formulario, solicitudes de visita o llamada, leads del día actual y día de la semana objetivo.
- **Qué modelo:** `RandomForestRegressor` dentro de un `Pipeline` con imputación, escalado numérico y codificación categórica. Separación: 80 % entrenamiento y 20 % prueba, con `random_state=42`.
- **Cifras:** MAE del modelo 1,45 leads frente a 3,41 leads de la referencia de media.
- **Por qué me quedo con este:** El modelo sencillo reduce el error medio absoluto respecto a la predicción ingenua y el pipeline completo queda guardado para futuras inferencias.
- **Nota:** El pipeline de primera versión se valida solo con el CSV local privado. No se sube el CSV ni se despliega el modelo.
