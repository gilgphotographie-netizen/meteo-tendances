"""
Tendance 2 mois - Météo multi-modèles pour photographe - Gil Gautier ©2026 - www.gilgautier.com

Prototype (27/11/2026, point [237] de la todoliste abonnement) : écarts à la normale de la température
et de la pluie pour les mois qui viennent, d'après les prévisions saisonnières multi-modèles de
Copernicus (C3S, jeu « seasonal-postprocessed-single-levels » : anomalies mensuelles déjà corrigées
de leurs biais). Données sous licence CC BY 4.0 (usage commercial autorisé, citer la source).

Ce programme tourne sur GitHub Actions (jamais sur le PC de Gil). La clé Copernicus est rangée par
Gil dans le coffre du projet (secret CDSAPI_KEY) : elle n'apparaît ni dans le code ni dans le journal.

Sortie : sortie/tendance-2mois.json (grille sur la France) et sortie/rapport.txt (résumé lisible).
"""
import calendar
import datetime as dt
import glob
import json
import os
import sys
import time
import traceback
import zipfile

import numpy as np
import xarray as xr
import cdsapi

JEU = "seasonal-postprocessed-single-levels"
CENTRES = ["ecmwf", "meteo_france", "dwd", "cmcc", "ukmo", "ncep", "jma", "eccc"]
NOMS = {"ecmwf": "ECMWF (européen)", "meteo_france": "Météo-France", "dwd": "DWD (allemand)",
        "cmcc": "CMCC (italien)", "ukmo": "Met Office (britannique)", "ncep": "NCEP (américain)",
        "jma": "JMA (japonais)", "eccc": "ECCC (canadien)"}
ZONE = [51.5, -5.5, 41.0, 10.0]          # Nord, Ouest, Sud, Est : la France et ses abords
VARIABLES = ["2m_temperature_anomaly", "total_precipitation_anomalous_rate_of_accumulation"]
MOIS_ECHEANCE = ["1", "2", "3", "4"]     # 1 = mois de départ de la prévision
POINTS = {"Dole": (47.09, 5.49)}         # points résumés dans le rapport (prototype)
# systèmes à essayer si les contraintes du jeu de données sont illisibles (le plus récent d'abord)
CANDIDATS = {"ecmwf": ["51"], "meteo_france": ["9", "8"], "dwd": ["22", "21"], "cmcc": ["4", "35"],
             "ukmo": ["605", "604", "603", "602"], "ncep": ["2"], "jma": ["3"], "eccc": ["5", "4", "3", "2"]}
SORTIE = "sortie"
URL = os.environ.get("CDSAPI_URL", "https://cds.climate.copernicus.eu/api")


def journal(*m):
    print(*m, flush=True)


def departs_possibles(aujourdhui):
    """Mois de départ à essayer : le mois en cours (publié vers le 13), puis le précédent."""
    a, m = aujourdhui.year, aujourdhui.month
    pa, pm = (a, m - 1) if m > 1 else (a - 1, 12)
    return [(a, m), (pa, pm)]


def systemes_valides(centre, annee, mois):
    """Valeurs de « system » acceptées pour ce centre et ce départ (la plus récente d'abord),
    d'après les contraintes du jeu de données ; liste vide si rien n'est publié."""
    try:
        from ecmwf.datastores import Client
        c = Client(url=URL, key=os.environ.get("CDSAPI_KEY"))
        r = c.apply_constraints(JEU, {"originating_centre": centre, "year": str(annee),
                                      "month": f"{mois:02d}", "product_type": "ensemble_mean"})
        s = r.get("system", []) if isinstance(r, dict) else []
        return sorted(s, key=lambda x: int(x) if str(x).isdigit() else 0, reverse=True)
    except Exception as e:
        journal(f"  contraintes illisibles pour {centre} {annee}-{mois:02d} : {e}")
        return None   # None = on ne sait pas (on essaiera quand même) ; [] = rien de publié


def requete(centre, systeme, annee, mois):
    return {"originating_centre": centre, "system": str(systeme), "variable": VARIABLES,
            "product_type": ["ensemble_mean"], "year": [str(annee)], "month": [f"{mois:02d}"],
            "leadtime_month": MOIS_ECHEANCE, "data_format": "netcdf", "download_format": "zip",
            "area": ZONE}


def dossier_de(centre, systeme, annee, mois):
    d = os.path.join(SORTIE, "brut", f"{centre}_{systeme}_{annee}{mois:02d}")
    os.makedirs(d, exist_ok=True)
    return d


def deballer(dossier, archive):
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            z.extractall(dossier)
        fichiers = sorted(glob.glob(os.path.join(dossier, "*.nc")))
    else:
        nc = os.path.join(dossier, "donnees.nc")
        os.replace(archive, nc)
        fichiers = [nc]
    if not fichiers:
        raise RuntimeError("archive vide")
    return fichiers


def telecharger(centre, systeme, annee, mois):
    """Ancienne méthode, en secours : une demande à la fois (bloquante)."""
    dossier = dossier_de(centre, systeme, annee, mois)
    archive = os.path.join(dossier, "donnees.zip")
    cdsapi.Client(url=URL, key=os.environ.get("CDSAPI_KEY"), quiet=True).retrieve(
        JEU, requete(centre, systeme, annee, mois), archive)
    return deballer(dossier, archive)


def lire_modele(centre, systeme, annee, mois, fichiers):
    ds = xr.merge([xr.open_dataset(f) for f in fichiers], compat="override")
    t, p = champ(ds, ["t2a", "2m_temperature", "t2m"]), champ(ds, ["tpara", "precip", "tp"])
    if t is None or p is None:
        raise RuntimeError(f"variables introuvables : {list(ds.data_vars)}")
    journal(f"  {centre} ok : {list(ds.data_vars)}, dimensions {dict(ds.sizes)}")
    return {"centre": centre, "systeme": str(systeme), "annee": annee, "mois": mois,
            "temp": ramener(t), "pluie": ramener(p)}


def choisir(centre, aujourdhui):
    """(système, année, mois) le plus récent publié pour ce centre, ou None."""
    for annee, mois in departs_possibles(aujourdhui):
        systemes = systemes_valides(centre, annee, mois)
        if systemes == []:
            journal(f"{centre} : rien de publié pour le départ {annee}-{mois:02d}")
            continue
        liste = systemes if systemes is not None else CANDIDATS.get(centre, [])
        if liste:
            return liste[0], annee, mois
    return None


FILE_PLEINE = "maximum number queued"   # refus de Copernicus quand trop de demandes attendent pour ce jeu
EN_MEME_TEMPS = int(os.environ.get("EN_MEME_TEMPS", "2"))   # demandes en cours à la fois
ESSAIS_MAX = 4                            # envois au plus pour un centre refusé pour « file pleine »


def en_parallele(aujourdhui, delai_s):
    """27/11/2026 : la 1re exécution attendait chaque centre l'un après l'autre (le DWD est resté 80 min dans la
    file de Copernicus) ; les 8 demandes partaient donc ensemble.
    15/12/2026 (point [341], Gil : « Oui, corrige ») : Copernicus refuse maintenant les envois groupés (7 refus sur 8,
    « Maximum number queued requests for this dataset has been reached. Please configure your scripts to request
    data sequentially ») : au plus EN_MEME_TEMPS demandes en cours ; dès qu'une se termine, la suivante part ; une
    demande refusée pour « file pleine » est remise en fin de liste (ESSAIS_MAX envois au plus). On calcule avec les
    modèles arrivés avant le délai ; les autres sont annulés."""
    from ecmwf.datastores import Client
    c = Client(url=URL, key=os.environ.get("CDSAPI_KEY"))
    file = []                                   # [(centre, s, a, m, essais)] pas encore envoyés
    for centre in CENTRES:
        ch = choisir(centre, aujourdhui)
        if ch:
            file.append((centre, *ch, 0))
    attente, resultats, fin = {}, [], time.time() + delai_s

    def remettre(centre, s, a, m, essais, raison):
        if essais < ESSAIS_MAX:
            file.append((centre, s, a, m, essais))
            journal(f"  {centre} : file de Copernicus pleine, renvoi plus tard ({essais}/{ESSAIS_MAX})")
        else:
            journal(f"  {centre} : abandonné après {essais} refus ({raison[:200]})")

    while (file or attente) and time.time() < fin:
        while file and len(attente) < EN_MEME_TEMPS:
            centre, s, a, m, essais = file.pop(0)
            try:
                attente[centre] = (c.submit(JEU, requete(centre, s, a, m)), s, a, m, essais + 1)
                journal(f"{centre} système {s}, départ {a}-{m:02d} : demande envoyée (envoi n° {essais + 1})")
            except Exception as e:
                if FILE_PLEINE in str(e).lower():
                    remettre(centre, s, a, m, essais + 1, str(e))
                    break                       # file pleine : on attend qu'une demande en cours se termine
                journal(f"{centre} : envoi refusé ({e})")
        time.sleep(20)
        for centre in list(attente):
            r, s, a, m, essais = attente[centre]
            try:
                etat = str(r.status).lower()
            except Exception as e:
                etat = f"illisible ({e})"
            if "success" in etat:
                try:
                    dossier = dossier_de(centre, s, a, m)
                    archive = os.path.join(dossier, "donnees.zip")
                    r.download(archive)
                    resultats.append(lire_modele(centre, s, a, m, deballer(dossier, archive)))
                except Exception as e:
                    journal(f"  {centre} : lecture impossible ({e})")
                    traceback.print_exc()
                del attente[centre]
            elif "fail" in etat or "reject" in etat or "dismiss" in etat:
                raison = ""
                try:
                    r.get_results()
                except Exception as e:
                    raison = str(e)
                del attente[centre]
                if FILE_PLEINE in raison.lower():
                    remettre(centre, s, a, m, essais, raison)
                    continue
                journal(f"  {centre} : demande refusée par Copernicus ({etat}) - requête : {requete(centre, s, a, m)}")
                journal(f"  {centre} : raison donnée par Copernicus : {raison[:1500]}")
                try:
                    journal(f"  {centre} : réponse brute : {str(r.json)[:1500]}")
                except Exception as e:
                    journal(f"  {centre} : réponse brute illisible ({e})")
        journal(f"  … {len(resultats)} modèle(s) reçu(s), {len(attente)} en cours "
                f"({', '.join(attente) or 'aucun'}), {len(file)} à envoyer, {max(0, int(fin - time.time()))} s restantes")
    for centre, (r, *_x) in attente.items():
        journal(f"{centre} : trop lent, abandonné pour cette fois")
        try:
            r.delete()
        except Exception:
            pass
    for centre, *_x in file:
        journal(f"{centre} : pas envoyé faute de temps")
    return resultats


def champ(ds, mots):
    for v in ds.data_vars:
        if any(m in v.lower() for m in mots):
            return ds[v]
    return None


def dim_echeance(da):
    for d in da.dims:
        dl = d.lower()
        if "forecastmonth" in dl or "leadtime" in dl or dl in ("step", "forecast_period"):
            return d
    return None


def ramener(da):
    """Garde (échéance, latitude, longitude) : moyenne sur toute autre dimension (départ, membre…)."""
    lat = next(d for d in da.dims if d.lower().startswith("lat"))
    lon = next(d for d in da.dims if d.lower().startswith("lon"))
    ech = dim_echeance(da)
    autres = [d for d in da.dims if d not in (lat, lon, ech)]
    if autres:
        da = da.mean(dim=autres, skipna=True)
    if ech is None:
        da = da.expand_dims("ech")
        ech = "ech"
    da = da.transpose(ech, lat, lon)
    return da.rename({ech: "ech", lat: "lat", lon: "lon"}).sortby("lat").sortby("lon")


def mois_suivant(annee, mois, k):
    m = mois - 1 + k
    return annee + m // 12, m % 12 + 1


def principal():
    os.makedirs(SORTIE, exist_ok=True)
    if not os.environ.get("CDSAPI_KEY"):
        journal("ERREUR : clé Copernicus absente (secret CDSAPI_KEY du projet).")
        sys.exit(1)
    aujourdhui = dt.date.today()
    delai = int(os.environ.get("DELAI_MINUTES", "40")) * 60
    try:
        resultats = en_parallele(aujourdhui, delai)   # [{centre, systeme, annee, mois, temp, pluie}]
    except ImportError as e:
        journal(f"envoi en parallèle impossible ({e}) : une demande à la fois")
        resultats = []
        for centre in CENTRES:
            ch = choisir(centre, aujourdhui)
            if not ch:
                continue
            try:
                resultats.append(lire_modele(centre, *ch, telecharger(centre, *ch)))
            except Exception as e2:
                journal(f"  {centre} : échec ({e2})")
    if not resultats:
        journal("ERREUR : aucun modèle n'a pu être lu.")
        sys.exit(1)

    # départ commun : le plus récent ; on ne garde que les modèles partis ce mois-là
    depart = max((r["annee"], r["mois"]) for r in resultats)
    garde = [r for r in resultats if (r["annee"], r["mois"]) == depart]
    ref = garde[0]["temp"]
    nb_ech = min(int(r["temp"].sizes["ech"]) for r in garde)
    mois_lib = []
    for k in range(nb_ech):
        a, m = mois_suivant(depart[0], depart[1], k)
        mois_lib.append(f"{a}-{m:02d}")

    def aligner(da):
        return da.isel(ech=slice(0, nb_ech)).sel(lat=ref["lat"], lon=ref["lon"], method="nearest") \
                 .assign_coords(lat=ref["lat"], lon=ref["lon"])

    T = np.stack([aligner(r["temp"]).values for r in garde])                 # °C (écart à la normale)
    jours = np.array([calendar.monthrange(*map(int, x.split("-")))[1] for x in mois_lib])
    P = np.stack([aligner(r["pluie"]).values for r in garde]) * 1000 * 86400 * jours[None, :, None, None]   # mm sur le mois
    tm, pm = np.nanmean(T, axis=0), np.nanmean(P, axis=0)
    accord_t = np.sum(np.sign(T) == np.sign(tm)[None], axis=0)               # modèles du même avis que la moyenne
    accord_p = np.sum(np.sign(P) == np.sign(pm)[None], axis=0)

    def arr(x, d=1):
        return np.round(np.nan_to_num(x, nan=0.0), d).tolist()

    lat, lon = ref["lat"].values, ref["lon"].values
    points = {}
    for nom, (la, lo) in POINTS.items():
        i, j = int(np.abs(lat - la).argmin()), int(np.abs(lon - lo).argmin())
        points[nom] = {"lat": float(lat[i]), "lon": float(lon[j]), "mois": [
            {"mois": mois_lib[k], "temp": round(float(tm[k, i, j]), 1), "pluie_mm": round(float(pm[k, i, j])),
             "accord_temp": int(accord_t[k, i, j]), "accord_pluie": int(accord_p[k, i, j]), "nb_modeles": len(garde),
             "par_modele": {r["centre"]: {"temp": round(float(T[n, k, i, j]), 1), "pluie_mm": round(float(P[n, k, i, j]))}
                            for n, r in enumerate(garde)}}
            for k in range(nb_ech)]}

    sortie = {
        "source": "Copernicus Climate Change Service (C3S), prévisions saisonnières multi-modèles, écarts à la normale",
        "licence": "CC BY 4.0 : contient des informations modifiées du Copernicus Climate Change Service",
        "calcule_le": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "depart": f"{depart[0]}-{depart[1]:02d}", "mois": mois_lib,
        "modeles": [{"centre": r["centre"], "nom": NOMS.get(r["centre"], r["centre"]), "systeme": r["systeme"]} for r in garde],
        "ecartes": [{"centre": r["centre"], "depart": f"{r['annee']}-{r['mois']:02d}"} for r in resultats
                    if all(r is not g for g in garde)],
        "unites": {"temp": "°C d'écart à la normale (moyenne des modèles)", "pluie": "mm d'écart sur le mois",
                   "accord": "nombre de modèles du même avis que la moyenne"},
        "grille": {"lat": arr(lat, 2), "lon": arr(lon, 2)},
        "temp": arr(tm, 1), "pluie": arr(pm, 0), "accord_temp": accord_t.tolist(), "accord_pluie": accord_p.tolist(),
        # 28/11/2026 : grilles modèle par modèle (même ordre que « modeles »), pour les ronds de chaque modèle sur la page
        "modeles_temp": arr(T, 1), "modeles_pluie": arr(P, 0),
        "points": points,
    }
    with open(os.path.join(SORTIE, "tendance-2mois.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, separators=(",", ":"))

    lignes = [f"Tendance Copernicus, départ {sortie['depart']}, {len(garde)} modèles : "
              + ", ".join(m["nom"] for m in sortie["modeles"])]
    for nom, pt in points.items():
        lignes.append(f"\n{nom} (point de grille {pt['lat']}, {pt['lon']}) :")
        for x in pt["mois"]:
            lignes.append(f"  {x['mois']} : température {x['temp']:+.1f} °C ({x['accord_temp']}/{x['nb_modeles']} modèles d'accord), "
                          f"pluie {x['pluie_mm']:+d} mm ({x['accord_pluie']}/{x['nb_modeles']})")
            lignes.append("     " + " · ".join(f"{c} {v['temp']:+.1f} °C {v['pluie_mm']:+d} mm" for c, v in x["par_modele"].items()))
    rapport = "\n".join(lignes)
    with open(os.path.join(SORTIE, "rapport.txt"), "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    journal("\n" + rapport)


if __name__ == "__main__":
    principal()
