# Tendance 1 mois (semaines 1 à 4) d'après le modèle américain CFSv2 - prototype du 28/11/2026 ([237], Gil Gautier).
# Source : NOAA CPC, écarts à la normale par semaine, moyenne de 16 scénarios, normale 1999-2010, grille 2,5°
#   https://www.cpc.ncep.noaa.gov/products/CFSv2/weekly/data/CFSv2.{tmpsfc|prec}.AAAAMMJJ.wkly.anom.nc
# Données du gouvernement américain : domaine public. Publiées chaque jour (fichier de la veille).
# Sortie : sortie/tendance-1mois.json (grille France + points) et sortie/rapport-1mois.txt
import datetime as dt
import json
import os
import sys
import urllib.request

import numpy as np
from netCDF4 import Dataset

BASE = "https://www.cpc.ncep.noaa.gov/products/CFSv2/weekly/data/CFSv2.{v}.{d}.wkly.anom.nc"
ZONE = (41.0, 52.0, -5.5, 10.0)          # sud, nord, ouest, est : la France et ses abords
POINTS = {"Dole": (47.09, 5.49)}         # points résumés dans le rapport (prototype)
SORTIE = "sortie"


def journal(*m):
    print(*m, flush=True)


def telecharger(var, jour):
    url = BASE.format(v=var, d=jour.strftime("%Y%m%d"))
    chemin = os.path.join(SORTIE, "brut", f"{var}_{jour:%Y%m%d}.nc")
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "meteo-tendances (prototype)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(chemin, "wb") as f:
        f.write(r.read())
    return chemin


def dernier_jour(aujourdhui):
    """Le fichier le plus récent publié (aujourd'hui, sinon les 4 jours précédents)."""
    for k in range(0, 5):
        j = aujourdhui - dt.timedelta(days=k)
        try:
            return j, telecharger("tmpsfc", j), telecharger("prec", j)
        except Exception as e:
            journal(f"pas de fichier du {j} ({e})")
    raise RuntimeError("aucun fichier CFSv2 trouvé sur les 5 derniers jours")


def lire(chemin):
    ds = Dataset(chemin)
    lat, lon = ds["lat"][:].astype(float), ds["lon"][:].astype(float)
    a = ds["anom"]
    val = np.ma.filled(a[0, :, 0, :, :].astype(float), np.nan)        # (semaine, lat, lon)
    val[val <= -9990] = np.nan
    t0 = dt.date(2021, 1, 1)
    debuts = [t0 + dt.timedelta(days=int(x)) for x in ds["time"][:]]
    meta = {k: a.getncattr(k) for k in a.ncattrs() if k in ("target_period", "initial_time", "climatoloy_period", "units")}
    ds.close()
    lon = np.where(lon > 180, lon - 360, lon)                            # 0..360 -> -180..180
    ordre = np.argsort(lon)
    return lat, lon[ordre], val[:, :, ordre], debuts, meta


def decouper(lat, lon, val):
    s, n, o, e = ZONE
    il = np.where((lat >= s - 2.5) & (lat <= n + 2.5))[0]
    jl = np.where((lon >= o - 2.5) & (lon <= e + 2.5))[0]
    return lat[il], lon[jl], val[:, il][:, :, jl]


def au_point(lat, lon, val, la, lo):
    """Interpolation bilinéaire (grille de 2,5°)."""
    i = np.searchsorted(lat, la) - 1
    j = np.searchsorted(lon, lo) - 1
    i, j = max(0, min(i, len(lat) - 2)), max(0, min(j, len(lon) - 2))
    fy = (la - lat[i]) / (lat[i + 1] - lat[i])
    fx = (lo - lon[j]) / (lon[j + 1] - lon[j])
    v = val[:, i:i + 2, j:j + 2]
    return ((1 - fy) * (1 - fx) * v[:, 0, 0] + (1 - fy) * fx * v[:, 0, 1] + fy * (1 - fx) * v[:, 1, 0] + fy * fx * v[:, 1, 1])


def arrondi(x, n=1):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def principal():
    os.makedirs(SORTIE, exist_ok=True)
    jour, ft, fp = dernier_jour(dt.date.today())
    latT, lonT, T, debuts, metaT = lire(ft)
    latP, lonP, P, debutsP, metaP = lire(fp)
    if debuts != debutsP:
        raise RuntimeError("semaines différentes entre température et pluie")
    P = P * 7.0                                                          # mm par jour -> mm sur la semaine
    la, lo, Tz = decouper(latT, lonT, T)
    _, _, Pz = decouper(latP, lonP, P)
    semaines = [{"debut": d.isoformat(), "fin": (d + dt.timedelta(days=6)).isoformat()} for d in debuts]
    points = {}
    for nom, (pla, plo) in POINTS.items():
        t, p = au_point(la, lo, Tz, pla, plo), au_point(la, lo, Pz, pla, plo)
        points[nom] = [{**s, "temp": arrondi(t[k]), "pluie": arrondi(p[k], 0)} for k, s in enumerate(semaines)]
    sortie = {
        "source": "NOAA CPC - CFSv2, moyenne de 16 scénarios, écart à la normale 1999-2010 (domaine public)",
        "emission": jour.isoformat(), "calcule": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "unites": {"temp": "°C (écart à la normale, température de surface)", "pluie": "mm sur la semaine (écart à la normale)"},
        "semaines": semaines,
        "grille": {"lat": [float(x) for x in la], "lon": [float(x) for x in lo],
                   "temp": [[[arrondi(v) for v in r] for r in s] for s in Tz],
                   "pluie": [[[arrondi(v, 0) for v in r] for r in s] for s in Pz]},
        "points": points,
    }
    with open(os.path.join(SORTIE, "tendance-1mois.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False)
    lignes = [f"Tendance 1 mois CFSv2, fichier du {jour:%d/%m/%Y} (période {metaT.get('target_period', '?')})"]
    for nom, liste in points.items():
        lignes.append(f"{nom} :")
        for s in liste:
            d0, d1 = dt.date.fromisoformat(s["debut"]), dt.date.fromisoformat(s["fin"])
            lignes.append(f"  {d0:%d/%m} -> {d1:%d/%m} : temp {s['temp']:+.1f} °C, pluie {s['pluie']:+.0f} mm")
    rapport = "\n".join(lignes)
    with open(os.path.join(SORTIE, "rapport-1mois.txt"), "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    journal(rapport)


if __name__ == "__main__":
    try:
        principal()
    except Exception as e:
        journal(f"ERREUR : {e}")
        sys.exit(1)
