"""Hauteur de neige au sol mesurée par les postes de Météo-France (point [242], Gil, 28/11/2026).

Source : jeu ouvert « Données climatologiques de base - horaires » de Météo-France (data.gouv.fr, Licence Ouverte 2.0),
un fichier CSV compressé par département (H_<dép>_latest-<a1>-<a2>.csv.gz), mis à jour chaque jour vers 4h45 UTC.
Champ NEIGETOT : hauteur de neige totale au sol (cm) ; HNEIGEF : neige fraîche tombée en 6 h (cm) ; heures en UTC.

Pour chaque poste qui a mesuré la neige dans les 3 derniers jours : la dernière mesure, celle de 24 h avant (même heure)
et la dernière neige fraîche. Écrit sortie/neige-fr.json (petit fichier lu par la page météo, ligne « Neige au sol »).
Aucune clé, aucun compte : fichiers publics.
"""
import csv
import datetime as dt
import gzip
import io
import json
import os
import sys
import time
import urllib.request

# Départements de montagne validés par Gil le 28/11/2026 (Alpes, Jura et Vosges, Pyrénées, Massif Central, Corse)
DEPARTEMENTS = ['73', '74', '38', '05', '04', '06', '26',
                '25', '39', '01', '88', '68', '90',
                '09', '31', '64', '65', '66', '11',
                '15', '63', '43', '48',
                '20']   # Corse : un seul fichier « 20 » chez Météo-France (pas 2A / 2B)
BASE = 'https://meteofrance.s3.sbg.io.cloud.ovh.net/data/synchro_ftp/BASE/HOR/'
AGE_MAX_H = 72          # un poste dont la dernière mesure de neige a plus de 3 jours est ignoré
SORTIE = 'sortie/neige-fr.json'


def periodes_possibles(maintenant):
    """Noms de période possibles du fichier « latest » (il change au 1er janvier) : le plus probable d'abord."""
    a = maintenant.year
    return [f'latest-{a - 1}-{a}', f'latest-{a}-{a + 1}', f'latest-{a - 2}-{a - 1}']


def ouvrir(url, essais=3):
    for k in range(essais):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'meteo-tendances (neige)'}), timeout=180)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if k == essais - 1:
                raise
        except Exception:
            if k == essais - 1:
                raise
        time.sleep(5 * (k + 1))
    return None


def lire_departement(dep, maintenant, rapport):
    rep = None
    for p in periodes_possibles(maintenant):
        rep = ouvrir(f'{BASE}H_{dep}_{p}.csv.gz')
        if rep is not None:
            nom = f'H_{dep}_{p}.csv.gz'
            break
    if rep is None:
        rapport.append(f'{dep} : fichier introuvable')
        return []
    brut = rep.read()
    postes = {}
    with gzip.open(io.BytesIO(brut), 'rt', encoding='utf-8', newline='') as fh:
        r = csv.reader(fh, delimiter=';')
        h = next(r)
        ix = {k: i for i, k in enumerate(h)}
        if 'NEIGETOT' not in ix:
            rapport.append(f'{dep} : pas de colonne NEIGETOT dans {nom}')
            return []
        iN, iD, iF = ix['NEIGETOT'], ix['AAAAMMJJHH'], ix.get('HNEIGEF')
        limite = (maintenant - dt.timedelta(hours=AGE_MAX_H + 30)).strftime('%Y%m%d%H')
        for row in r:
            if len(row) <= iN:
                continue
            d = row[iD]
            if d < limite:
                continue   # seules les 4 dernières journées servent
            v, f = row[iN].strip(), (row[iF].strip() if iF is not None and len(row) > iF else '')
            if v == '' and f == '':
                continue
            k = row[ix['NUM_POSTE']]
            s = postes.setdefault(k, {'id': k, 'nom': row[ix['NOM_USUEL']].strip(), 'lat': row[ix['LAT']], 'lon': row[ix['LON']],
                                      'alt': row[ix['ALTI']], 'mesures': {}, 'fraiche': None})
            if v != '':
                try:
                    s['mesures'][d] = float(v.replace(',', '.'))
                except ValueError:
                    pass
            if f != '':
                try:
                    fv = float(f.replace(',', '.'))
                    if s['fraiche'] is None or d >= s['fraiche'][0]:
                        s['fraiche'] = (d, fv)
                except ValueError:
                    pass
    sortie = []
    seuil = (maintenant - dt.timedelta(hours=AGE_MAX_H)).strftime('%Y%m%d%H')
    for s in postes.values():
        if not s['mesures']:
            continue
        d = max(s['mesures'])
        if d < seuil:
            continue
        t = dt.datetime.strptime(d, '%Y%m%d%H')
        d24 = (t - dt.timedelta(hours=24)).strftime('%Y%m%d%H')
        try:
            lat, lon, alt = float(s['lat'].replace(',', '.')), float(s['lon'].replace(',', '.')), round(float(s['alt'].replace(',', '.')))
        except ValueError:
            continue
        p = {'id': s['id'], 'nom': s['nom'], 'lat': round(lat, 4), 'lon': round(lon, 4), 'alt': alt,
             'hs': round(s['mesures'][d]), 't': t.strftime('%Y-%m-%dT%H:00Z'),
             'hs24': round(s['mesures'][d24]) if d24 in s['mesures'] else None}
        if s['fraiche'] and s['fraiche'][0] >= (t - dt.timedelta(hours=24)).strftime('%Y%m%d%H'):
            p['fraiche'] = round(s['fraiche'][1])
            p['tf'] = dt.datetime.strptime(s['fraiche'][0], '%Y%m%d%H').strftime('%Y-%m-%dT%H:00Z')
        sortie.append(p)
    rapport.append(f'{dep} : {nom}, {len(brut) // 1024} Ko, {len(sortie)} poste(s) avec une hauteur de neige récente')
    return sortie


def main():
    maintenant = dt.datetime.utcnow()
    rapport, postes = [], []
    for dep in DEPARTEMENTS:
        try:
            postes += lire_departement(dep, maintenant, rapport)
        except Exception as e:   # un département en panne ne bloque pas les autres
            rapport.append(f'{dep} : erreur {e}')
    postes.sort(key=lambda p: p['id'])
    os.makedirs('sortie', exist_ok=True)
    res = {'maj': maintenant.strftime('%Y-%m-%dT%H:%MZ'), 'source': 'Météo-France, données climatologiques de base horaires (Licence Ouverte 2.0)',
           'unite': 'cm', 'departements': DEPARTEMENTS, 'postes': postes}
    with open(SORTIE, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    texte = '\n'.join(rapport) + f'\nTotal : {len(postes)} postes ; neige mesurée (≥ 1 cm) sur {sum(1 for p in postes if p["hs"] >= 1)} postes.'
    with open('sortie/rapport-neige.txt', 'w', encoding='utf-8') as f:
        f.write(texte + '\n')
    print(texte)
    if not postes:
        sys.exit('Aucun poste lu : rien n\'est déposé.')


if __name__ == '__main__':
    main()
