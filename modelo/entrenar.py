"""Entrena los modelos de CPA y ROAS estimado del día siguiente.

Uso (desde modelo/):  .venv/bin/python entrenar.py
Escribe modelo.joblib (los dos pipelines) y metricas.json.
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from pistas import BASES, COLUMNAS_NUMERO, COLUMNAS_TEXTO, OBJETIVOS, construir_ejemplos, predecir, preparar

AQUI = Path(__file__).resolve().parent
CSV = AQUI.parent / "datos" / "meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv"
INICIO_EXAMEN = pd.Timestamp("2026-11-08")  # últimos 18 días: examen
SEMILLA = 42


def nuevo_pipeline() -> Pipeline:
    pasos = ColumnTransformer([
        ("texto", OneHotEncoder(handle_unknown="ignore"), COLUMNAS_TEXTO),
        ("numero", SimpleImputer(strategy="median"), COLUMNAS_NUMERO),
    ])
    bosque = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=SEMILLA, n_jobs=-1)
    return Pipeline([("preparar", pasos), ("modelo", bosque)])


def main():
    ejemplos = construir_ejemplos(pd.read_csv(CSV))
    aprender = ejemplos[ejemplos["fecha_manana"] < INICIO_EXAMEN]
    examen = ejemplos[ejemplos["fecha_manana"] >= INICIO_EXAMEN]
    print(f"Ejemplos: {len(ejemplos)} · aprender {len(aprender)} · examen {len(examen)}")
    print(f"Examen: {examen['fecha_manana'].min().date()} a {examen['fecha_manana'].max().date()}\n")

    modelos, metricas = {}, {
        "examen": {
            "desde": str(examen["fecha_manana"].min().date()),
            "hasta": str(examen["fecha_manana"].max().date()),
            "filas": len(examen),
        },
        "filas_aprender": len(aprender),
    }
    for nombre, col in OBJETIVOS.items():
        # El modelo aprende el cambio respecto a la media de 7 días (ver pistas.BASES).
        modelos[nombre] = nuevo_pipeline().fit(preparar(aprender), aprender[col] / aprender[BASES[nombre]])
    predicciones = predecir(modelos, examen)

    for nombre, col in OBJETIVOS.items():
        y_apr, y_exa = aprender[col], examen[col]
        # Predicción ingenua del curso: la media de lo aprendido.
        mae_media = mean_absolute_error(y_exa, [y_apr.mean()] * len(y_exa))
        # Referencia extra: "mañana igual que la media de los últimos 7 días".
        mae_7d = mean_absolute_error(y_exa, examen[BASES[nombre]])
        mae_modelo = mean_absolute_error(y_exa, predicciones[nombre])
        metricas[nombre] = {
            "mae_modelo": round(mae_modelo, 3),
            "mae_ingenua_media": round(mae_media, 3),
            "mae_ingenua_7d": round(mae_7d, 3),
            "media_real_examen": round(y_exa.mean(), 3),
        }
        unidad = "€/lead" if nombre == "cpa" else ""
        print(f"{nombre.upper()} (error medio absoluto en el examen) {unidad}")
        print(f"  ingenua (media):        {mae_media:.3f}")
        print(f"  ingenua (media 7 días): {mae_7d:.3f}")
        print(f"  modelo:                 {mae_modelo:.3f}\n")

    metricas["modelo"] = "RandomForestRegressor (300 árboles, min_samples_leaf=3) en Pipeline; predice el cambio respecto a la media de 7 días"
    joblib.dump(modelos, AQUI / "modelo.joblib", compress=3)
    (AQUI / "metricas.json").write_text(json.dumps(metricas, indent=2, ensure_ascii=False) + "\n")
    print(f"Guardado modelo.joblib ({(AQUI / 'modelo.joblib').stat().st_size / 1e6:.2f} MB) y metricas.json")


if __name__ == "__main__":
    main()
