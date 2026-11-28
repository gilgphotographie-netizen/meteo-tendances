# Diagnostic (28/11/2026) : valeurs acceptées par Copernicus pour les centres refusés (400 Bad Request).
import json
import os

from ecmwf.datastores import Client

JEU = "seasonal-postprocessed-single-levels"
c = Client(url=os.environ.get("CDSAPI_URL", "https://cds.climate.copernicus.eu/api"), key=os.environ.get("CDSAPI_KEY"))
for centre in ["cmcc", "ukmo", "ncep", "ecmwf"]:
    for base in ({"originating_centre": centre},
                 {"originating_centre": centre, "year": "2026", "month": "11"},
                 {"originating_centre": centre, "year": "2026", "month": "11", "product_type": "ensemble_mean"}):
        try:
            r = c.apply_constraints(JEU, base)
            court = {k: (v if len(v) < 15 else v[:6] + ["…"] + v[-3:]) for k, v in r.items()} if isinstance(r, dict) else r
            print(centre, json.dumps(base, ensure_ascii=False), "->", json.dumps(court, ensure_ascii=False), flush=True)
        except Exception as e:
            print(centre, json.dumps(base), "-> ERREUR", e, flush=True)
