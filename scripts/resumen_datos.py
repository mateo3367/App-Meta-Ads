"""Resumen del CSV de campañas: cifras para la web y para datos.md.

Uso: python3 scripts/resumen_datos.py
Solo librería estándar.
"""
import csv
from collections import defaultdict
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "datos" / "meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv"

with RUTA.open(encoding="utf-8") as f:
    filas = list(csv.DictReader(f))

fechas = sorted({r["fecha"] for r in filas})
print(f"Filas: {len(filas)}")
print(f"Columnas: {len(filas[0])}")
print(f"Periodo: {fechas[0]} a {fechas[-1]} ({len(fechas)} días)")
print(f"Campañas: {len({r['campana_id'] for r in filas})}")
vacios = sum(1 for r in filas for v in r.values() if v == "")
print(f"Celdas vacías: {vacios}")

def suma(col, rs=filas):
    return sum(float(r[col]) for r in rs)

gasto, imp, clics, leads, valor = (suma(c) for c in
    ["importe_gastado_eur", "impresiones", "clics_enlace", "conversiones_leads", "valor_conversion_eur"])
print(f"\nTotal gasto: {gasto:.2f} EUR")
print(f"Total leads: {leads:.0f}")
print(f"CPA global: {gasto/leads:.2f} EUR/lead")
print(f"CTR global: {100*clics/imp:.2f} %")
print(f"ROAS estimado global: {valor/gasto:.2f}")

por_camp = defaultdict(list)
for r in filas:
    por_camp[(r["campana_id"], r["campana_nombre"])].append(r)
print("\nPor campaña:")
for (cid, nombre), rs in sorted(por_camp.items()):
    g, l, c, i = suma("importe_gastado_eur", rs), suma("conversiones_leads", rs), suma("clics_enlace", rs), suma("impresiones", rs)
    print(f"  {cid} {nombre}: gasto {g:.2f} EUR, leads {l:.0f}, CPA {g/l:.2f}, CTR {100*c/i:.2f} %")

eventos = defaultdict(int)
for r in filas:
    eventos[r["evento_externo"]] += 1
print("\nFilas por evento_externo:", dict(eventos))
