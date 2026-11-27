# Normales 1991-2020 de température et de pluie, mois par mois, sur la France (ERA5, Copernicus) - 28/11/2026 ([237], Gil Gautier).
# Servent à exprimer le consensus des 14 jours en écart à la normale (tendance 1 mois, semaines 1-2).
# Source : reanalysis-era5-single-levels-monthly-means (moyennes mensuelles), grille 0,25° (environ 25 km), licence CC BY 4.0.
# À lancer une seule fois (le résultat ne change pas) : sortie/normales-era5.json
#   temp[mois][lat][lon] : température moyenne à 2 m (°C) ; pluie[mois][lat][lon] : pluie moyenne (mm par jour) ;
#   alt[lat][lon] : altitude de la case (m), pour ramener la température à l'altitude d'un lieu (−0,65 °C par 100 m).
import glob
import json
import os
import sys
import zipfile

import cdsapi
import numpy as np
import xarray as xr

ZONE = [51.5, -5.5, 41.0, 10.0]            # Nord, Ouest, Sud, Est
ANNEES = [str(a) for a in range(1991, 2021)]
MOIS = [f"{m:02d}" for m in range(1, 13)]
JEU = "reanalysis-era5-single-levels-monthly-means"
SORTIE = "sortie"
POINTS = {"Dole": (47.09, 5.49, 200), "Creux du Van": (46.93, 6.72, 1400)}
GRADIENT = -0.0065


def journal(*m):
    print(*m, flush=True)


def recuperer(req, nom):
    dossier = os.path.join(SORTIE, "brut", nom)
    os.makedirs(dossier, exist_ok=True)
    cible = os.path.join(dossier, "donnees")
    cdsapi.Client(url=os.environ.get("CDSAPI_URL", "https://cds.climate.copernicus.eu/api"),
                  key=os.environ.get("CDSAPI_KEY"), quiet=True).retrieve(JEU, req, cible)
    if zipfile.is_zipfile(cible):
        with zipfile.ZipFile(cible) as z:
            z.extractall(dossier)
        fichiers = sorted(glob.glob(os.path.join(dossier, "*.nc")))
    else:
        os.replace(cible, cible + ".nc")
        fichiers = [cible + ".nc"]
    ds = xr.merge([xr.open_dataset(f) for f in fichiers], compat="override")
    journal(f"  {nom} : {list(ds.data_vars)}, dimensions {dict(ds.sizes)}")
    return ds


def dim_temps(da):
    return next(d for d in da.dims if "time" in d.lower())


def arr(x, n=1):
    return None if not np.isfinite(x) else round(float(x), n)


def principal():
    if not os.environ.get("CDSAPI_KEY"):
        journal("ERREUR : clé Copernicus absente (secret CDSAPI_KEY du projet).")
        sys.exit(1)
    os.makedirs(SORTIE, exist_ok=True)
    journal("Demande 1/2 : température et pluie, 1991-2020 (moyennes mensuelles)")
    ds = recuperer({"product_type": ["monthly_averaged_reanalysis"], "variable": ["2m_temperature", "total_precipitation"],
                    "year": ANNEES, "month": MOIS, "time": ["00:00"], "area": ZONE,
                    "data_format": "netcdf", "download_format": "unarchived"}, "climat")
    journal("Demande 2/2 : altitude des cases (géopotentiel)")
    dz = recuperer({"product_type": ["monthly_averaged_reanalysis"], "variable": ["geopotential"],
                    "year": ["2020"], "month": ["01"], "time": ["00:00"], "area": ZONE,
                    "data_format": "netcdf", "download_format": "unarchived"}, "relief")
    t2m = ds["t2m"] - 273.15
    tp = ds["tp"] * 1000.0                   # moyennes mensuelles ERA5 : mètres par jour -> mm par jour
    tt = dim_temps(t2m)
    tn = t2m.groupby(f"{tt}.month").mean(tt)
    pn = tp.groupby(f"{dim_temps(tp)}.month").mean(dim_temps(tp))
    z = dz["z"]
    z = z.isel({d: 0 for d in z.dims if "time" in d.lower()}) / 9.80665
    lat = [float(x) for x in t2m["latitude"].values]
    lon = [float(x) for x in t2m["longitude"].values]
    sortie = {
        "source": "ERA5 (Copernicus Climate Change Service), moyennes mensuelles 1991-2020, licence CC BY 4.0",
        "periode": "1991-2020", "lat": lat, "lon": lon,
        "unites": {"temp": "°C, moyenne à 2 m (jour et nuit)", "pluie": "mm par jour", "alt": "m (relief du modèle)"},
        "alt": [[arr(v, 0) for v in r] for r in z.values],
        "temp": [[[arr(v) for v in r] for r in tn.sel(month=m).values] for m in range(1, 13)],
        "pluie": [[[arr(v, 2) for v in r] for r in pn.sel(month=m).values] for m in range(1, 13)],
    }
    with open(os.path.join(SORTIE, "normales-era5.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False)
    lignes = ["Normales ERA5 1991-2020 (moyenne à 2 m ; pluie en mm par mois de 30 jours)"]
    for nom, (la, lo, alt) in POINTS.items():
        tp_ = tn.sel(latitude=la, longitude=lo, method="nearest")
        pp_ = pn.sel(latitude=la, longitude=lo, method="nearest")
        zc = float(z.sel(latitude=la, longitude=lo, method="nearest"))
        corr = GRADIENT * (alt - zc)
        lignes.append(f"{nom} (case à {zc:.0f} m, lieu à {alt} m, correction {corr:+.1f} °C) :")
        for m in range(1, 13):
            lignes.append(f"  mois {m:2d} : {float(tp_.sel(month=m)) + corr:5.1f} °C, {float(pp_.sel(month=m)) * 30:4.0f} mm")
    rapport = "\n".join(lignes)
    with open(os.path.join(SORTIE, "rapport-normales.txt"), "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    journal(rapport)
    journal(f"Fichier : {os.path.getsize(os.path.join(SORTIE, 'normales-era5.json')) // 1024} Ko")


if __name__ == "__main__":
    principal()
