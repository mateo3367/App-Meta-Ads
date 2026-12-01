"""Pistas (columnas) del modelo y cómo se preparan.

Lo usan entrenar.py y main.py: así un dato nuevo pasa por los mismos pasos
que los datos con los que aprendió el modelo.

Idea: con el historial de una campaña hasta HOY (los últimos 7 días) y el
evento previsto para MAÑANA, predecir el CPA y el ROAS estimado de MAÑANA.
"""
import pandas as pd

VENTANA = 7  # días de historial que necesita cada predicción

EVENTOS = ["Ninguno", "Fin de semana", "Jornada Puertas Abiertas", "Fatiga creativa"]

COLUMNAS_TEXTO = ["campana_id", "evento_hoy", "evento_manana"]
COLUMNAS_NUMERO = [
    "dia_semana_manana",  # 0 = lunes ... 6 = domingo
    "gasto_hoy", "impresiones_hoy", "clics_hoy", "leads_hoy",
    "cpa_hoy", "roas_hoy", "ctr_hoy",
    "gasto_7d", "leads_7d", "cpa_7d", "roas_7d",
]
COLUMNAS = COLUMNAS_TEXTO + COLUMNAS_NUMERO
OBJETIVOS = {"cpa": "cpa_manana", "roas": "roas_manana"}
# Cada modelo aprende CUÁNTO cambia mañana respecto a la media de 7 días
# (respuesta / base). Así no se queda atascado en los valores que ya vio.
BASES = {"cpa": "cpa_7d", "roas": "roas_7d"}

# Columnas del CSV / de Supabase que hacen falta en el historial.
COLUMNAS_DIARIAS = [
    "fecha", "campana_id", "evento_externo", "importe_gastado_eur",
    "impresiones", "clics_enlace", "conversiones_leads", "valor_conversion_eur",
]


def _cociente(a, b):
    return float(a) / float(b) if float(b) else 0.0


def pistas_desde_historial(historial: pd.DataFrame, evento_manana: str) -> dict:
    """Pistas para el día siguiente al último del historial.

    historial: filas diarias de UNA campaña (COLUMNAS_DIARIAS), al menos VENTANA días.
    """
    h = historial.sort_values("fecha").tail(VENTANA)
    if len(h) < VENTANA:
        raise ValueError(f"Hacen falta {VENTANA} días de historial y hay {len(h)}.")
    if h["campana_id"].nunique() != 1:
        raise ValueError("El historial debe ser de una sola campaña.")
    hoy = h.iloc[-1]
    manana = pd.Timestamp(hoy["fecha"]) + pd.Timedelta(days=1)
    gasto_7d = h["importe_gastado_eur"].sum()
    leads_7d = h["conversiones_leads"].sum()
    return {
        "campana_id": hoy["campana_id"],
        "evento_hoy": hoy["evento_externo"],
        "evento_manana": evento_manana,
        "dia_semana_manana": manana.dayofweek,
        "gasto_hoy": hoy["importe_gastado_eur"],
        "impresiones_hoy": hoy["impresiones"],
        "clics_hoy": hoy["clics_enlace"],
        "leads_hoy": hoy["conversiones_leads"],
        "cpa_hoy": _cociente(hoy["importe_gastado_eur"], hoy["conversiones_leads"]),
        "roas_hoy": _cociente(hoy["valor_conversion_eur"], hoy["importe_gastado_eur"]),
        "ctr_hoy": _cociente(hoy["clics_enlace"], hoy["impresiones"]),
        "gasto_7d": gasto_7d,
        "leads_7d": leads_7d,
        "cpa_7d": _cociente(gasto_7d, leads_7d),
        "roas_7d": _cociente(h["valor_conversion_eur"].sum(), gasto_7d),
    }


def construir_ejemplos(diario: pd.DataFrame) -> pd.DataFrame:
    """Una fila por campaña y día con 7 días de historial y día siguiente conocido.

    Añade las respuestas (cpa_manana, roas_manana) y la fecha de mañana para separar
    entrenamiento y examen. Solo lo usa el entrenamiento.
    """
    diario = diario.copy()
    diario["fecha"] = pd.to_datetime(diario["fecha"])
    filas = []
    for _, c in diario.sort_values("fecha").groupby("campana_id"):
        c = c.reset_index(drop=True)
        for i in range(VENTANA - 1, len(c) - 1):
            manana = c.iloc[i + 1]
            p = pistas_desde_historial(c.iloc[i - VENTANA + 1: i + 1], manana["evento_externo"])
            p["fecha_manana"] = manana["fecha"]
            p["cpa_manana"] = _cociente(manana["importe_gastado_eur"], manana["conversiones_leads"])
            p["roas_manana"] = _cociente(manana["valor_conversion_eur"], manana["importe_gastado_eur"])
            filas.append(p)
    return pd.DataFrame(filas)


def preparar(tabla: pd.DataFrame) -> pd.DataFrame:
    """Deja las pistas con el orden y los tipos que espera el modelo."""
    t = tabla[COLUMNAS].copy()
    for col in COLUMNAS_TEXTO:
        t[col] = t[col].astype(str)
    for col in COLUMNAS_NUMERO:
        t[col] = pd.to_numeric(t[col], errors="coerce").astype(float)
    return t


def predecir(modelos: dict, tabla: pd.DataFrame) -> dict:
    """Predicciones de CPA y ROAS estimado: cambio previsto x media de 7 días."""
    x = preparar(tabla)
    return {nombre: modelos[nombre].predict(x) * x[BASES[nombre]].to_numpy() for nombre in OBJETIVOS}
