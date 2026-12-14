# Fiabiliser le consensus, étape A (28/11/2026, point [238], Gil Gautier) : mesure ; depuis le 14/12/2026 (page 4.2), « biais_global » et
# « poids » servent à corriger les températures de la page (méthode « corrigée et pondérée », toutes stations confondues).
# Chaque nuit : lit les archives du suivi de fiabilité (prévisions des 6 modèles et du consensus, mesures des stations officielles)
# par le script « Météo multi-modèle », calcule sur 30 jours glissants le biais de chaque modèle (par station et échéance) et un poids
# de performance, puis rejoue les 14 derniers jours en n'utilisant que ce qui était connu la veille de chaque prévision.
# Variantes comparées : consensus archivé, moyenne simple des modèles, moyenne pondérée, moyenne corrigée, corrigée et pondérée.
# Sorties : sortie/correction.json (corrections, poids, bilan) et sortie/correction-bilan.md (lisible).
import csv
import datetime as dt
import io
import json
import os
import sys
import urllib.request

URL = os.environ.get("ARCHIVES_URL", "https://script.google.com/macros/s/AKfycbwDhZToVj9OONunGEKDSp7qR9HI1C3AecQByecrqR34JhOb8_ameW-F1iOqYxKXdqh69w/exec")
MODELES = ["meteofrance_seamless", "ecmwf_ifs025", "ecmwf_aifs025_single", "icon_seamless", "ukmo_seamless", "gfs_seamless"]
NOMS = {"meteofrance_seamless": "Météo-France", "ecmwf_ifs025": "ECMWF", "ecmwf_aifs025_single": "ECMWF IA", "icon_seamless": "ICON",
        "ukmo_seamless": "Met Office", "gfs_seamless": "GFS"}
FENETRE = 30      # jours d'apprentissage
ATTENUATION = 7   # biais atténué : b * n / (n + 7) (peu de jours = petite correction)
JOURS_TEST = 14   # jours rejoués
SORTIE = "sortie"


def lire(f):
    dossier = os.environ.get("ARCHIVES_DOSSIER")   # essai local : lire les fichiers du Drive directement
    if dossier:
        with open(os.path.join(dossier, f"meteo-suivi-{f}.csv"), encoding="utf-8") as h:
            txt = h.read()
    else:
        with urllib.request.urlopen(f"{URL}?donnees=archives&f={f}", timeout=120) as r:
            txt = r.read().decode("utf-8")
    if not txt.strip() or ";" not in txt.splitlines()[0]:
        raise RuntimeError(f"archive « {f} » vide ou illisible (script météo à jour ?)")
    return list(csv.DictReader(io.StringIO(txt), delimiter=";"))


def num(v):
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return None


def moy(l):
    return sum(l) / len(l) if l else None


def jour(s):
    return dt.date.fromisoformat(s)


def principal():
    P, O = lire("previsions"), lire("observations")
    obs = {(o["station"], o["date"]): o for o in O}
    # paires prévision / mesure : (source, station, échéance, date visée, date d'émission, variable) -> erreur
    paires = []
    for p in P:
        o = obs.get((p["station"], p["date"]))
        if not o:
            continue
        for v in ("tmax", "tmin", "pluie"):
            f, m = num(p[v]), num(o[v])
            if f is not None and m is not None:
                paires.append((p["source"], p["station"], p["echeance"], p["date"], p["emission"], v, f, m))
    dates = sorted({x[3] for x in paires})
    if len(dates) < 10:
        raise RuntimeError(f"trop peu de jours mesurés ({len(dates)})")
    print(f"{len(P)} prévisions, {len(O)} mesures, {len(dates)} jours mesurés du {dates[0]} au {dates[-1]}", flush=True)

    def apprendre(avant):
        """biais (par source, station, échéance, variable) et poids (par source, échéance, variable) sur les FENETRE jours avant « avant »."""
        debut = (jour(avant) - dt.timedelta(days=FENETRE)).isoformat()
        err, errg, errb = {}, {}, {}
        for s, st, e, d, em, v, f, m in paires:
            if s not in MODELES or not (debut <= d < avant) or v == "pluie":
                continue
            err.setdefault((s, st, e, v), []).append(f - m)
            errg.setdefault((s, e, v), []).append(abs(f - m))
            errb.setdefault((s, e, v), []).append(f - m)
        biais = {k: moy(l) * len(l) / (len(l) + ATTENUATION) for k, l in err.items()}
        apprendre.biais_global = {k: moy(l) * len(l) / (len(l) + ATTENUATION) for k, l in errb.items()}
        poids = {}
        for (s, e, v), l in errg.items():
            poids[(s, e, v)] = 1 / max(0.3, moy(l)) ** 2
        return biais, poids

    # prévisions rangées par (station, date visée, échéance)
    prev = {}
    for p in P:
        prev.setdefault((p["station"], p["date"], p["echeance"]), {})[p["source"]] = p
    test = [d for d in dates[-JOURS_TEST:]]
    VAR = ["consensus", "moyenne", "ponderee", "corrigee", "corrigee_ponderee"]
    sc = {(var, e, v): [] for var in VAR for e in ("1", "2", "3") for v in ("tmax", "tmin")}
    pluie = {(var, e): [0, 0] for var in ("consensus", "vote_pondere") for e in ("1", "2", "3")}
    memo = {}
    for (st, d, e), src in prev.items():
        if d not in test:
            continue
        o = obs.get((st, d))
        if not o:
            continue
        em = next(iter(src.values()))["emission"]
        if em not in memo:
            memo[em] = apprendre(em)          # seulement ce qui était mesuré avant l'émission
        biais, poids = memo[em]
        for v in ("tmax", "tmin"):
            m = num(o[v])
            if m is None:
                continue
            vals = [(s, num(src[s][v])) for s in MODELES if s in src and num(src[s][v]) is not None]
            if len(vals) < 4:
                continue
            c = num(src["consensus"][v]) if "consensus" in src else None
            if c is not None:
                sc[("consensus", e, v)].append(abs(c - m))
            w = {s: poids.get((s, e, v), 1.0) for s, _ in vals}
            cor = {s: x - biais.get((s, st, e, v), 0.0) for s, x in vals}
            sc[("moyenne", e, v)].append(abs(moy([x for _, x in vals]) - m))
            sc[("ponderee", e, v)].append(abs(sum(w[s] * x for s, x in vals) / sum(w.values()) - m))
            sc[("corrigee", e, v)].append(abs(moy(list(cor.values())) - m))
            sc[("corrigee_ponderee", e, v)].append(abs(sum(w[s] * cor[s] for s, _ in vals) / sum(w.values()) - m))
        # pluie : jour de pluie (au moins 1 mm) bien annoncé, consensus contre vote des modèles pondéré par leur réussite passée
        mp = num(o["pluie"])
        if mp is not None:
            if "consensus" in src and num(src["consensus"]["pluie"]) is not None:
                pluie[("consensus", e)][0] += (num(src["consensus"]["pluie"]) >= 1) == (mp >= 1)
                pluie[("consensus", e)][1] += 1
            vp = [(s, num(src[s]["pluie"])) for s in MODELES if s in src and num(src[s]["pluie"]) is not None]
            if len(vp) >= 4:
                wp = {s: poids.get((s, e, "tmax"), 1.0) for s, _ in vp}   # faute de mieux : réussite en température
                part = sum(wp[s] for s, x in vp if x >= 1) / sum(wp.values())
                pluie[("vote_pondere", e)][0] += (part >= 0.5) == (mp >= 1)
                pluie[("vote_pondere", e)][1] += 1

    biais_j, poids_j = apprendre((jour(dates[-1]) + dt.timedelta(days=1)).isoformat())
    bilan = {var: {e: {v: {"erreur": round(moy(sc[(var, e, v)]), 2) if sc[(var, e, v)] else None, "n": len(sc[(var, e, v)])}
                       for v in ("tmax", "tmin")} for e in ("1", "2", "3")} for var in VAR}
    bilan_pluie = {var: {e: {"justes": round(100 * a / n) if n else None, "n": n} for e, (a, n) in
                         ((e, pluie[(var, e)]) for e in ("1", "2", "3"))} for var in ("consensus", "vote_pondere")}
    sortie = {
        "calcule": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "etape": "A : mesure ; biais_global et poids appliqués aux températures de la page depuis la 4.2 (14/12/2026)",
        "jours_mesures": len(dates), "periode": [dates[0], dates[-1]], "jours_rejoues": test,
        "fenetre_jours": FENETRE, "attenuation": ATTENUATION,
        "bilan": bilan, "bilan_pluie": bilan_pluie,
        "poids": {f"{s}|{e}|{v}": round(w, 3) for (s, e, v), w in poids_j.items()},
        # 14/12/2026 (version 4.2 de la page, bilan n° 3, point 4) : erreur moyenne de chaque modèle, toutes stations confondues, lue par la
        # page pour corriger n'importe quel lieu (rejoué : maximales J+1 1,48 -> 1,46 °C, minimales 1,50 -> 1,46 °C)
        "biais_global": {f"{s}|{e}|{v}": round(b, 2) for (s, e, v), b in apprendre.biais_global.items()},
        "corrections": {f"{s}|{st}|{e}|{v}": round(b, 2) for (s, st, e, v), b in biais_j.items() if abs(b) >= 0.05},
    }
    os.makedirs(SORTIE, exist_ok=True)
    with open(os.path.join(SORTIE, "correction.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, separators=(",", ":"))
    NV = {"consensus": "Consensus actuel", "moyenne": "Moyenne simple des 6 modèles", "ponderee": "Moyenne pondérée (réussite passée)",
          "corrigee": "Moyenne corrigée des biais", "corrigee_ponderee": "Corrigée et pondérée"}
    L = [f"# Fiabiliser le consensus : bilan du {dt.date.today():%d/%m/%Y} (étape A, mesure seulement)", "",
         f"{len(dates)} jours mesurés ({dates[0]} au {dates[-1]}), {len(test)} derniers jours rejoués avec seulement ce qui était connu la veille. "
         f"Apprentissage sur {FENETRE} jours glissants. Erreur moyenne en °C (plus petit = mieux).", "",
         "| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |", "|---|---|---|---|---|---|---|"]
    for var in VAR:
        cel = [str(bilan[var][e][v]["erreur"]).replace(".", ",") if bilan[var][e][v]["erreur"] is not None else "-"
               for v in ("tmax", "tmin") for e in ("1", "2", "3")]
        L.append(f"| {NV[var]} | " + " | ".join(cel) + " |")
    L += ["", "Pluie (au moins 1 mm) : jours justes", "", "| Méthode | J+1 | J+2 | J+3 |", "|---|---|---|---|"]
    for var, nom in (("consensus", "Consensus actuel"), ("vote_pondere", "Vote des modèles pondéré")):
        L.append(f"| {nom} | " + " | ".join(f"{bilan_pluie[var][e]['justes']} %" if bilan_pluie[var][e]["justes"] is not None else "-"
                                              for e in ("1", "2", "3")) + " |")
    L += ["", "Poids de réussite à J+1 (maximales) : " + ", ".join(
        f"{NOMS[s]} {poids_j.get((s, '1', 'tmax'), 0):.2f}" for s in MODELES), ""]
    rapport = "\n".join(L)
    with open(os.path.join(SORTIE, "correction-bilan.md"), "w", encoding="utf-8") as f:
        f.write(rapport + "\n")
    print(rapport, flush=True)


if __name__ == "__main__":
    try:
        principal()
    except Exception as e:
        print(f"ERREUR : {e}", flush=True)
        sys.exit(1)
