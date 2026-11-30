# Mi idea

> Con exportaciones históricas de campañas de *paid media* quiero predecir el ROAS estimado o la probabilidad de que una campaña supere el umbral de CPA objetivo en los próximos días.

- **Aprobada:** Pendiente de confirmar.
- **Qué hace el usuario con la predicción:** Consultar el rendimiento por campaña, comparar campañas y simular presupuestos. El perfil de usuario está pendiente de concretar.
- **Cómo sabré si funciona:** Pendiente de definir.

## Las 4 piezas en acción

1. **Web (Supabase + Vercel):** Dashboard protegido con inicio de sesión, métricas por campaña, histórico y simulador rápido de presupuesto.
2. **API de ML:** Modelo de predicción de rendimiento o CPA esperado según parámetros de campaña y tendencia reciente.
3. **Servidor MCP:** Permite consultar, por ejemplo: «Compara el ROAS predicho de estas dos campañas y dime cuál tiene más riesgo de disparar el CPA».
4. **Agente autónomo:** Vigila métricas periódicamente y envía una alerta al móvil si una campaña degrada su rendimiento o supera el límite de gasto o CPA configurado.

## Cambios

[Si la idea cambia, apunta aquí la fecha y por qué. La frase de arriba es siempre la actual.]
