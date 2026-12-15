# Tendance des jours 15 à 21 : fiabilisation (15/12/2026, Gil Gautier : « il va falloir que tu fiabilises les prévisions de 15 à 21 jours »,
# étapes 1, 2 et 5 retenues par Gil ; pas d'écart à la normale ni de résumé de la semaine à l'écran).
# Chaque jour, après le suivi de fiabilité de 10h (mesures de la veille) :
#  1. MESURE : lit l'archive « t21 » du script Google (pour 12 stations : scénarios américains GEFS, canadiens GEM, les deux mélangés,
#     CFSv2 ajouté à la normale, et la normale ERA5 du jour) et la compare aux mesures des stations ;
#  2. SOURCES : calcule l'ensemble décalé (3 derniers calculs, poids 0,5 / 0,3 / 0,2) et le mélange de la page
#     (GEFS, GEM et CFSv2 pondérés, puis décalé) ;
#  5. CORRECTION : sur 60 jours glissants, apprend le biais de chaque source, les poids du mélange et un recalage de la probabilité
#     de pluie ; tant qu'il y a moins de 10 jours mesurés, la page garde les réglages de départ (« actif » : false).
# Sorties : sortie/correction-t21.json (lu par la page) et sortie/correction-t21-bilan.md (repris dans le rapport de fiabilité).
import csv
import datetime as dt
import io
import json
import os
import urllib.request

URL = os.environ.get("ARCHIVES_URL", "https://script.google.com/macros/s/AKfycbwDhZToVj9OONunGEKDSp7qR9HI1C3AecQByecrqR34JhOb8_ameW-F1iOqYxKXdqh69w/exec")
SORTIE = "sortie"
FENETRE = 60                 # jours d'apprentissage (dates visées)
JOURS_MIN = 10               # dates visées mesurées avant d'appliquer quoi que ce soit
ATTENUATION = 30             # biais et poids atténués : x * n / (n + 30)
POIDS_DEPART = {"gefs": 0.45, "gem": 0.30, "cfs": 0.25}   # = 3/4 des 52 scénarios (31 + 21) et 1/4 de CFSv2
DECALAGE = [0.5, 0.3, 0.2]   # calcul du jour, de la veille, de l'avant-veille
NOMS = {"gefs": "Scénarios américains (GEFS, 31)", "gem": "Scénarios canadiens (GEM, 21)", "ens": "Les 52 scénarios mélangés (page jusqu'à la 4.4.15)",
        "cfs": "CFSv2 (écart de la semaine + normale)", "decale": "52 scénarios, 3 derniers calculs", "melange": "Mélange de la page (réglages de départ)",
        "appris": "Mélange corrigé par les scores", "normale": "Normale ERA5 (temps de saison)"}


def lire(f):
    dossier = os.environ.get("ARCHIVES_DOSSIER")   # essai local : fichiers du Drive
    if dossier:
        nom = "meteo-suivi-t21.csv" if f == "t21" else f"meteo-suivi-{f}.csv"
        with open(os.path.join(dossier, nom), encoding="utf-8") as h:
            txt = h.read()
    else:
        with urllib.request.urlopen(f"{URL}?donnees=archives&f={f}", timeout=120) as r:
            txt = r.read().decode("utf-8")
    if not txt.strip() or ";" not in txt.splitlines()[0]:
        return []
    return list(csv.DictReader(io.StringIO(txt), delimiter=";"))


def num(v):
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return None


def moy(l):
    return sum(l) / len(l) if l else None


def fr(x, d=1):
    return "-" if x is None else f"{x:.{d}f}".replace(".", ",")


def melange(sources, poids, biais):
    """température moyenne du jour mélangée (sources : dict source -> tmoy), poids renormalisés sur les sources présentes"""
    t, w = 0.0, 0.0
    for s, p in poids.items():
        v = sources.get(s)
        if v is not None and p > 0:
            t += p * (v - biais.get(s, 0.0))
            w += p
    return t / w if w else None


def decale(valeurs):
    """valeurs : liste [calcul du jour, veille, avant-veille] (None si absent) -> moyenne pondérée"""
    t, w = 0.0, 0.0
    for v, p in zip(valeurs, DECALAGE):
        if v is not None:
            t += p * v
            w += p
    return t / w if w else None


def principal():
    T, O = lire("t21"), lire("observations")
    os.makedirs(SORTIE, exist_ok=True)
    aujourdhui = dt.date.today()
    obs = {}
    for o in O:
        a, b, p = num(o.get("tmin")), num(o.get("tmax")), num(o.get("pluie"))
        if a is not None and b is not None:
            obs[(o["station"], o["date"])] = {"t": (a + b) / 2, "pluie": p}
    # (station, date visée, émission) -> {source: ligne}
    G = {}
    for r in T:
        G.setdefault((r["station"], r["date"], r["emission"]), {})[r["source"]] = r
    depuis = min((r["emission"] for r in T), default=None)

    def tm(g, s):
        return num(g[s]["tmoy"]) if g and s in g else None

    def pp(g, s):
        return num(g[s]["probPluie"]) if g and s in g else None

    def veille(st, d, em, k):
        return G.get((st, d, (dt.date.fromisoformat(em) - dt.timedelta(days=k)).isoformat()))

    # paires : une par (station, date visée, émission) d'échéance 15 à 21 et mesurée
    paires = []
    for (st, d, em), g in G.items():
        o = obs.get((st, d))
        ech = (dt.date.fromisoformat(d) - dt.date.fromisoformat(em)).days + 1
        if not o or not 15 <= ech <= 21 or "ens" not in g:
            continue
        gs = [g, veille(st, d, em, 1), veille(st, d, em, 2)]
        x = {"station": st, "date": d, "emission": em, "ech": ech, "obs": o["t"], "pluie_vue": o["pluie"],
             "norm": num(g["ens"].get("normT")), "src": {s: tm(g, s) for s in ("gefs", "gem", "ens", "cfs")},
             "decale": decale([tm(h, "ens") for h in gs]), "pdecale": decale([pp(h, "ens") for h in gs]),
             "pens": pp(g, "ens"), "pgefs": pp(g, "gefs"), "pgem": pp(g, "gem"),
             "mix": [{s: tm(h, s) for s in ("gefs", "gem", "cfs")} if h else None for h in gs]}
        paires.append(x)

    # ---- 5. apprentissage sur les 60 derniers jours visés ----
    limite = (aujourdhui - dt.timedelta(days=FENETRE)).isoformat()
    A = [p for p in paires if p["date"] >= limite]
    jours = sorted({p["date"] for p in A})
    n = len(jours)
    biais, poids = {}, dict(POIDS_DEPART)
    for s in ("gefs", "gem", "cfs"):
        e = [p["src"][s] - p["obs"] for p in A if p["src"][s] is not None]
        biais[s] = round(moy(e) * n / (n + ATTENUATION), 2) if e else 0.0
    mse = {}
    for s in ("gefs", "gem", "cfs"):
        e = [(p["src"][s] - biais[s] - p["obs"]) ** 2 for p in A if p["src"][s] is not None]
        mse[s] = moy(e) if len(e) >= 20 else None
    if all(mse[s] for s in mse):
        inv = {s: 1 / mse[s] for s in mse}
        tot = sum(inv.values())
        f = n / (n + ATTENUATION)
        poids = {s: round((1 - f) * POIDS_DEPART[s] + f * inv[s] / tot, 3) for s in mse}
    # pluie : p' = c + k (p - c), c = part des jours de pluie mesurés (1 mm et plus), k qui minimise le score de Brier
    P = [(p["pdecale"], 1.0 if p["pluie_vue"] >= 1 else 0.0) for p in A if p["pdecale"] is not None and p["pluie_vue"] is not None]
    c = moy([o for _, o in P]) if P else None
    k = 1.0
    if P and c is not None:
        den = sum((q - c) ** 2 for q, _ in P)
        if den > 0:
            k = max(0.0, min(1.2, sum((q - c) * (o - c) for q, o in P) / den))
    actif = n >= JOURS_MIN
    # ensemble décalé gardé seulement s'il ne fait pas moins bien que le calcul du jour
    e_ens = moy([abs(p["src"]["ens"] - p["obs"]) for p in A if p["src"]["ens"] is not None])
    e_dec = moy([abs(p["decale"] - p["obs"]) for p in A if p["decale"] is not None])
    dec_actif = not (actif and e_ens is not None and e_dec is not None and e_dec > e_ens + 0.05)

    # ---- scores de chaque source (toute la période, pour le bilan) ----
    b0 = {"gefs": 0.0, "gem": 0.0, "cfs": 0.0}
    for p in paires:
        p["melange"] = decale([melange(m, POIDS_DEPART, b0) if m else None for m in p["mix"]])
        p["appris"] = (decale if dec_actif else (lambda v: v[0]))([melange(m, poids, biais) if m else None for m in p["mix"]]) if actif else None
        p["src"]["normale"] = p["norm"]
    lignes = []
    for s in ("gefs", "gem", "ens", "cfs", "decale", "melange", "appris", "normale"):
        def val(p):
            return p[s] if s in ("decale", "melange", "appris") else p["src"].get(s)
        E = [(val(p) - p["obs"], p) for p in paires if val(p) is not None]
        if not E:
            continue
        mieux = [1 if abs(e) < abs(p["norm"] - p["obs"]) else 0 for e, p in E if p["norm"] is not None]
        lignes.append((s, len(E), moy([abs(e) for e, _ in E]), moy([e for e, _ in E]), moy(mieux) if mieux else None))
    brier = []
    Pv = [p for p in paires if p["pluie_vue"] is not None]
    base = moy([1.0 if p["pluie_vue"] >= 1 else 0.0 for p in Pv]) if Pv else None
    for s, cle in (("gefs", "pgefs"), ("gem", "pgem"), ("ens", "pens"), ("decale", "pdecale")):
        E = [(p[cle] - (1.0 if p["pluie_vue"] >= 1 else 0.0)) ** 2 for p in Pv if p[cle] is not None]
        if E:
            brier.append((s, len(E), moy(E)))
    if base is not None and Pv:
        brier.append(("frequence", len(Pv), moy([(base - (1.0 if p["pluie_vue"] >= 1 else 0.0)) ** 2 for p in Pv])))
    par_ech = {}
    for p in paires:
        if p["melange"] is not None:
            par_ech.setdefault(p["ech"], []).append(abs(p["melange"] - p["obs"]))

    sortie = {"maj": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "depuis": depuis, "jours_mesures": n, "paires": len(A),
              "actif": actif, "biais": biais if actif else b0, "poids": poids if actif else POIDS_DEPART,
              "decalage": {"actif": dec_actif, "poids": DECALAGE},
              "pluie": {"actif": actif and bool(P), "c": round(c, 3) if c is not None else None, "k": round(k, 3)},
              "note": "Tendance des jours 15 à 21 : biais (°C) et poids des sources GEFS, GEM, CFSv2, ensemble décalé, recalage de la probabilité de pluie. Réglages de départ tant que actif = false."}
    with open(os.path.join(SORTIE, "correction-t21.json"), "w", encoding="utf-8") as h:
        json.dump(sortie, h, ensure_ascii=False, indent=1)

    L = ["# Tendance des jours 15 à 21 : fiabilisation (mesure et correction)", ""]
    L.append(f"Calcul du {aujourdhui.strftime('%d/%m/%Y')} ; archive depuis le {depuis or '-'} (12 stations des grands climats). "
             f"Jours visés mesurés sur {FENETRE} jours : {n} ; corrections appliquées par la page à partir de {JOURS_MIN} : "
             + ("**oui**." if actif else "**pas encore** (la page garde les réglages de départ)."))
    L.append("")
    if not paires:
        L += ["Pas encore de comparaison : la première tendance archivée vise un jour 15 jours plus tard, mesuré le lendemain.", ""]
    else:
        L += ["Écart moyen de la température moyenne du jour (°C) ; « plus juste » = part des fois où la source fait mieux que la normale "
              "(au-dessus de 50 %, elle apporte quelque chose).", "",
              "| Source | Comparaisons | Écart °C | Biais °C | Plus juste que la normale |", "|---|---|---|---|---|"]
        for s, nb, e, b, m in lignes:
            L.append(f"| {NOMS[s]} | {nb} | {fr(e)} | {fr(b)} | {fr(100 * m, 0) + ' %' if m is not None else '-'} |")
        L.append("")
        if brier:
            L += ["Probabilité de pluie (1 mm et plus) : score de Brier (0 = parfait ; la « fréquence » annonce toujours la part des jours de pluie mesurés).", "",
                  "| Source | Jours | Brier |", "|---|---|---|"]
            for s, nb, b in brier:
                L.append(f"| {'Fréquence des jours de pluie' if s == 'frequence' else NOMS[s]} | {nb} | {fr(b, 3)} |")
            L.append("")
        if par_ech:
            L += ["Mélange de la page, écart °C par échéance : " + " ; ".join(f"J{e} {fr(moy(v))} ({len(v)})" for e, v in sorted(par_ech.items())) + ".", ""]
    L += ["Réglages envoyés à la page : poids " + ", ".join(f"{s.upper()} {fr(100 * w, 0)} %" for s, w in sortie["poids"].items())
          + " ; biais " + ", ".join(f"{s.upper()} {fr(b)} °C" for s, b in sortie["biais"].items())
          + " ; ensemble décalé " + ("oui" if dec_actif else "non (fait moins bien)")
          + " ; pluie " + (f"recalée (c = {fr(sortie['pluie']['c'], 2)}, k = {fr(k, 2)})" if sortie["pluie"]["actif"] else "telle quelle") + ".", ""]
    with open(os.path.join(SORTIE, "correction-t21-bilan.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    principal()
