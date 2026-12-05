# Tendance 1 mois (semaines 1 à 4) d'après le modèle américain CFSv2 ([237] le 28/11/2026, [284] le 05/12/2026, Gil Gautier).
# Source : NOAA CPC, écarts à la normale par semaine, moyenne de 16 scénarios, normale 1999-2010, grille 2,5°
#   https://www.cpc.ncep.noaa.gov/products/CFSv2/weekly/data/CFSv2.{tmpsfc|prec}.AAAAMMJJ.wkly.anom.nc
# Depuis le 05/12/2026 ([284]) :
#   - « ensemble décalé » : les 8 dernières prévisions quotidiennes (environ 130 scénarios) sont moyennées, ce qui rend la
#     tendance plus stable d'un jour à l'autre ; l'écart entre elles donne la fourchette ;
#   - écart jour par jour (moyenne glissante sur 7 jours) pour tracer une courbe ;
#   - indices de circulation NAO et AO prévus par le NOAA (GEFS, 31 scénarios, 15 jours).
# Données du gouvernement américain : domaine public.
# Sortie : sortie/tendance-1mois.json (grille France + points) et sortie/rapport-1mois.txt
import csv
import datetime as dt
import io
import json
import os
import sys
import urllib.request
import warnings

import numpy as np
from netCDF4 import Dataset

BASE = "https://www.cpc.ncep.noaa.gov/products/CFSv2/weekly/data/CFSv2.{v}.{d}.wkly.anom.nc"
INDICES = {"nao": ("https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.nao.gefs.z500.120days.csv", "nao_index"),
           "ao": ("https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.ao.gefs.z1000.120days.csv", "ao_index")}
ZONE = (41.0, 52.0, -5.5, 10.0)          # sud, nord, ouest, est : la France et ses abords
POINTS = {"Dole": (47.09, 5.49)}         # points résumés dans le rapport
NB_EMISSIONS = 8                         # prévisions quotidiennes moyennées (ensemble décalé)
CHERCHE_JOURS = 11                       # on cherche ces 8 prévisions sur les 11 derniers jours
SORTIE = "sortie"
UA = {"User-Agent": "meteo-tendances (github.com/gilgphotographie-netizen/meteo-tendances)"}


def journal(*m):
    print(*m, flush=True)


def telecharger(var, jour):
    url = BASE.format(v=var, d=jour.strftime("%Y%m%d"))
    chemin = os.path.join(SORTIE, "brut", f"{var}_{jour:%Y%m%d}.nc")
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    if os.path.exists(chemin) and os.path.getsize(chemin) > 1000:
        return chemin
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
    with open(chemin, "wb") as f:
        f.write(data)
    return chemin


def emissions_disponibles(aujourdhui):
    """Les NB_EMISSIONS fichiers les plus récents (du plus ancien au plus récent)."""
    trouves = []
    for k in range(0, CHERCHE_JOURS):
        j = aujourdhui - dt.timedelta(days=k)
        try:
            trouves.append((j, telecharger("tmpsfc", j), telecharger("prec", j)))
        except Exception as e:
            journal(f"pas de fichier du {j} ({e})")
        if len(trouves) >= NB_EMISSIONS:
            break
    if not trouves:
        raise RuntimeError(f"aucun fichier CFSv2 trouvé sur les {CHERCHE_JOURS} derniers jours")
    return trouves[::-1]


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
    return lat[il], lon[jl], val[..., il, :][..., jl]


def au_point(lat, lon, val, la, lo):
    """Interpolation bilinéaire (grille de 2,5°)."""
    i = np.searchsorted(lat, la) - 1
    j = np.searchsorted(lon, lo) - 1
    i, j = max(0, min(i, len(lat) - 2)), max(0, min(j, len(lon) - 2))
    fy = (la - lat[i]) / (lat[i + 1] - lat[i])
    fx = (lo - lon[j]) / (lon[j + 1] - lon[j])
    v = val[..., i:i + 2, j:j + 2]
    return ((1 - fy) * (1 - fx) * v[..., 0, 0] + (1 - fy) * fx * v[..., 0, 1] + fy * (1 - fx) * v[..., 1, 0] + fy * fx * v[..., 1, 1])


def arrondi(x, n=1):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def grille_json(A, n=1):
    return [[arrondi(v, n) for v in r] for r in A]


def indice(nom, url, col):
    """Indice prévu par le GEFS : par jour, moyenne, 10e et 90e centiles, part des scénarios positifs."""
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        lignes = list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
    depart = max(l["time"] for l in lignes)
    par = {}
    for l in lignes:
        if l["time"] == depart:
            par.setdefault(l["valid_time"], []).append(float(l[col]))
    jours = [{"d": d, "moy": round(float(np.mean(v)), 2), "p10": round(float(np.percentile(v, 10)), 2),
              "p90": round(float(np.percentile(v, 90)), 2), "pos": round(sum(x > 0 for x in v) / len(v), 2), "n": len(v)}
             for d, v in sorted(par.items())]
    return {"depart": depart, "jours": jours}


def principal():
    os.makedirs(SORTIE, exist_ok=True)
    ems = emissions_disponibles(dt.date.today())
    jour = ems[-1][0]
    # --- chaque prévision : écarts hebdomadaires sur la zone
    E = []
    for j, ft, fp in ems:
        latT, lonT, T, debuts, metaT = lire(ft)
        latP, lonP, P, debutsP, _ = lire(fp)
        if debuts != debutsP:
            journal(f"{j} : semaines différentes entre température et pluie, prévision ignorée")
            continue
        la, lo, Tz = decouper(latT, lonT, T)
        _, _, Pz = decouper(latP, lonP, P)                               # mm par jour
        E.append({"jour": j, "debuts": debuts, "T": Tz, "P": Pz, "meta": metaT})
    if not E:
        raise RuntimeError("aucune prévision lisible")
    dern = E[-1]
    # --- écart jour par jour : chaque prévision donne la valeur de sa semaine à chacun de ses 7 jours
    debut = dern["debuts"][0]
    fin = dern["debuts"][-1] + dt.timedelta(days=6)
    nj = (fin - debut).days + 1
    forme = dern["T"].shape[1:]
    parT = np.full((len(E), nj + 6, *forme), np.nan)                     # 3 jours de marge de chaque côté pour le lissage
    parP = np.full((len(E), nj + 6, *forme), np.nan)
    for k, e in enumerate(E):
        for s, d in enumerate(e["debuts"]):
            for n in range(7):
                i = (d + dt.timedelta(days=n) - debut).days + 3
                if 0 <= i < nj + 6:
                    parT[k, i], parP[k, i] = e["T"][s], e["P"][s]
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        # moyenne glissante sur 7 jours de chaque prévision, puis moyenne et étendue entre prévisions
        lisT = np.stack([np.nanmean(parT[:, i - 3:i + 4], axis=1) for i in range(3, nj + 3)], axis=1)   # (prévision, jour, lat, lon)
        lisP = np.stack([np.nanmean(parP[:, i - 3:i + 4], axis=1) for i in range(3, nj + 3)], axis=1)
        eT, eP = np.nanmean(lisT, axis=0), np.nanmean(lisP, axis=0)
        tMin, tMax = np.nanmin(lisT, axis=0), np.nanmax(lisT, axis=0)
        nb = np.sum(np.isfinite(lisT[:, :, 0, 0]), axis=0)
    dates = [(debut + dt.timedelta(days=i)).isoformat() for i in range(nj)]
    # --- semaines de la dernière prévision, avec l'écart moyen des 8 prévisions (plus stable) ; même forme qu'avant le 05/12
    semaines = [{"debut": d.isoformat(), "fin": (d + dt.timedelta(days=6)).isoformat()} for d in dern["debuts"]]
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        Ts = np.stack([np.nanmean(eT[s * 7:s * 7 + 7], axis=0) for s in range(len(semaines))])
        Ps = np.stack([np.nanmean(eP[s * 7:s * 7 + 7], axis=0) * 7.0 for s in range(len(semaines))])   # mm sur la semaine
    points = {}
    for nom, (pla, plo) in POINTS.items():
        t, p = au_point(la, lo, Ts, pla, plo), au_point(la, lo, Ps, pla, plo)
        points[nom] = [{**s, "temp": arrondi(t[k]), "pluie": arrondi(p[k], 0)} for k, s in enumerate(semaines)]
    # --- indices de circulation (une panne du NOAA ne bloque pas la tendance)
    circulation = {}
    for nom, (url, col) in INDICES.items():
        try:
            circulation[nom] = indice(nom, url, col)
        except Exception as e:
            journal(f"indice {nom} indisponible ({e})")
    sortie = {
        "source": f"NOAA CPC - CFSv2, moyenne des {len(E)} dernières prévisions quotidiennes (16 scénarios chacune), écart à la normale 1999-2010 (domaine public)",
        "emission": jour.isoformat(), "calcule": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "unites": {"temp": "°C (écart à la normale, température de surface)", "pluie": "mm sur la semaine (écart à la normale)",
                   "jours.temp": "°C (écart du jour, moyenne glissante sur 7 jours)", "jours.pluie": "mm par jour (écart, moyenne glissante sur 7 jours)"},
        "semaines": semaines,
        "grille": {"lat": [float(x) for x in la], "lon": [float(x) for x in lo],
                   "temp": [grille_json(s) for s in Ts], "pluie": [grille_json(s, 0) for s in Ps]},
        "points": points,
        # [284] : courbe jour par jour
        "emissions": [e["jour"].isoformat() for e in E],
        "jours": {"dates": dates, "nb": [int(x) for x in nb],
                  "temp": [grille_json(g) for g in eT], "pluie": [grille_json(g, 2) for g in eP],
                  "temp_min": [grille_json(g) for g in tMin], "temp_max": [grille_json(g) for g in tMax]},
        # écart de température de chaque prévision, par semaine, pour l'indice de confiance
        "par_emission": [{"jour": e["jour"].isoformat(), "semaines": [d.isoformat() for d in e["debuts"]],
                          "temp": [grille_json(s) for s in e["T"]]} for e in E],
        "circulation": circulation,
    }
    with open(os.path.join(SORTIE, "tendance-1mois.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, separators=(",", ":"))
    lignes = [f"Tendance 1 mois CFSv2 : {len(E)} prévisions du {E[0]['jour']:%d/%m} au {jour:%d/%m/%Y} (période {dern['meta'].get('target_period', '?')})"]
    for nom, liste in points.items():
        lignes.append(f"{nom} :")
        for s in liste:
            d0, d1 = dt.date.fromisoformat(s["debut"]), dt.date.fromisoformat(s["fin"])
            lignes.append(f"  {d0:%d/%m} -> {d1:%d/%m} : temp {s['temp']:+.1f} °C, pluie {s['pluie']:+.0f} mm")
    for nom, c in circulation.items():
        lignes.append(f"{nom.upper()} (départ {c['depart']}) : " + ", ".join(f"{x['d'][5:]} {x['moy']:+.1f}" for x in c["jours"][::3]))
    rapport = "\n".join(lignes)
    with open(os.path.join(SORTIE, "rapport-1mois.txt"), "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    journal(rapport)
    journal(f"taille : {os.path.getsize(os.path.join(SORTIE, 'tendance-1mois.json')) // 1024} Ko")


if __name__ == "__main__":
    try:
        principal()
    except Exception as e:
        journal(f"ERREUR : {e}")
        sys.exit(1)
