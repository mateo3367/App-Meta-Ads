"""API del modelo: CPA y ROAS estimado del día siguiente de una campaña.
También sirve el MCP en /mcp (servidor_mcp.py), protegido con el token MCP_TOKEN.

En local (desde modelo/):  .venv/bin/uvicorn main:app --reload
En Render:                 uvicorn main:app --host 0.0.0.0 --port $PORT
"""
import json
from contextlib import asynccontextmanager  # MCP 1
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from pistas import EVENTOS, VENTANA, pistas_desde_historial, predecir
from servidor_mcp import app_mcp, mcp  # MCP 2

AQUI = Path(__file__).resolve().parent
MODELOS = joblib.load(AQUI / "modelo.joblib")  # se carga una sola vez, al arrancar
METRICAS = json.loads((AQUI / "metricas.json").read_text())

Evento = Literal[tuple(EVENTOS)]

@asynccontextmanager  # MCP 3: arranca el gestor de sesiones del MCP
async def arranque(app):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="App Meta Ads · modelo", version="1.0", lifespan=arranque)  # MCP 4
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app-meta-ads-sigma.vercel.app"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class Dia(BaseModel):
    """Un día del historial de la campaña (mismas columnas que la tabla de Supabase)."""
    fecha: date
    evento_externo: Evento
    importe_gastado_eur: float = Field(ge=0, le=100_000)
    impresiones: int = Field(ge=0, le=10_000_000)
    clics_enlace: int = Field(ge=0, le=1_000_000)
    conversiones_leads: int = Field(ge=0, le=100_000)
    valor_conversion_eur: float = Field(ge=0, le=10_000_000)


class Peticion(BaseModel):
    campana_id: str = Field(pattern=r"^CMP_[A-Z0-9_]{1,30}$", examples=["CMP_INM_03"])
    evento_manana: Evento = Field(description="Evento previsto para el día que se predice")
    historial: list[Dia] = Field(min_length=VENTANA, max_length=31,
                                 description=f"Los últimos días de la campaña, al menos {VENTANA}")


class Prediccion(BaseModel):
    campana_id: str
    fecha_prediccion: date
    cpa_eur_por_lead: float
    roas_estimado: float
    cpa_media_7d: float
    roas_media_7d: float
    error_medio_cpa: float
    error_medio_roas: float


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/info")
def info():
    return METRICAS


@app.post("/predict", response_model=Prediccion)
def predict(p: Peticion):
    historial = pd.DataFrame([d.model_dump() for d in p.historial]).sort_values("fecha")
    if historial["fecha"].duplicated().any():
        raise HTTPException(422, "El historial tiene fechas repetidas.")
    ultimos = historial.tail(VENTANA)
    if ultimos["conversiones_leads"].sum() == 0 or ultimos["importe_gastado_eur"].sum() == 0:
        raise HTTPException(422, f"En los últimos {VENTANA} días hace falta algún gasto y algún lead.")
    historial["campana_id"] = p.campana_id

    pistas = pistas_desde_historial(historial, p.evento_manana)
    pred = predecir(MODELOS, pd.DataFrame([pistas]))
    return Prediccion(
        campana_id=p.campana_id,
        fecha_prediccion=historial["fecha"].max() + timedelta(days=1),
        cpa_eur_por_lead=round(float(pred["cpa"][0]), 2),
        roas_estimado=round(float(pred["roas"][0]), 2),
        cpa_media_7d=round(pistas["cpa_7d"], 2),
        roas_media_7d=round(pistas["roas_7d"], 2),
        error_medio_cpa=METRICAS["cpa"]["mae_modelo"],
        error_medio_roas=METRICAS["roas"]["mae_modelo"],
    )


# MCP 5: el servidor MCP (pide token) en /mcp. Tiene que ser la ÚLTIMA línea.
app.mount("/", app_mcp)
