import csv
import statistics
from pathlib import Path


CSV_PATH = (
    Path(__file__).resolve().parents[2]
    / "meta_ads_inmobiliaria_4_campanas_90_dias-v2.csv"
)


def main():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {
            "fecha",
            "campana_nombre",
            "importe_gastado_eur",
            "impresiones",
            "clics_enlace",
            "conversiones_leads",
        }
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(f"Faltan columnas requeridas: {', '.join(sorted(missing_columns))}")

        rows = list(reader)

    cpas = []
    campaigns = {}
    total_spend = 0.0
    total_leads = 0
    total_impressions = 0
    total_clicks = 0
    for row in rows:
        spend = float(row["importe_gastado_eur"])
        leads = int(row["conversiones_leads"])
        impressions = int(row["impresiones"])
        clicks = int(row["clics_enlace"])
        total_spend += spend
        total_leads += leads
        total_impressions += impressions
        total_clicks += clicks
        campaign = campaigns.setdefault(
            row["campana_nombre"],
            {"spend": 0.0, "leads": 0, "impressions": 0, "clicks": 0},
        )
        campaign["spend"] += spend
        campaign["leads"] += leads
        campaign["impressions"] += impressions
        campaign["clicks"] += clicks
        if leads > 0:
            cpas.append((spend / leads, row))

    if not cpas:
        raise ValueError("No hay filas con leads para calcular el CPA.")

    median_cpa = statistics.median(cpa for cpa, _ in cpas)
    max_cpa, max_row = max(cpas, key=lambda item: item[0])

    print(f"Filas: {len(rows)}")
    print(f"Filas con leads (CPA calculable): {len(cpas)}")
    print(f"Mediana del CPA diario: {median_cpa:.2f} EUR/lead")
    print(
        "CPA diario máximo: "
        f"{max_cpa:.2f} EUR/lead "
        f"({max_row['fecha']}, {max_row['campana_nombre']})"
    )
    print(f"Gasto total: {total_spend:.2f} EUR")
    print(f"Leads totales: {total_leads}")
    print(f"CPA ponderado general: {total_spend / total_leads:.2f} EUR/lead")
    print(f"Impresiones totales: {total_impressions}")
    print(f"CTR agregado: {total_clicks / total_impressions * 100:.2f}%")
    print("Resumen por campaña:")
    for name, campaign in sorted(campaigns.items()):
        cpa = campaign["spend"] / campaign["leads"] if campaign["leads"] else None
        ctr = campaign["clicks"] / campaign["impressions"] * 100
        print(
            f"- {name}: {campaign['leads']} leads, "
            f"{campaign['spend']:.2f} EUR, "
            f"CPA {cpa:.2f} EUR/lead, CTR {ctr:.2f}%"
        )


if __name__ == "__main__":
    main()
