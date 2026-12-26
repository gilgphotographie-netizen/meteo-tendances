# Fiabiliser le consensus : bilan du 26/12/2026 (étape A, mesure seulement)

45 jours mesurés (2026-11-11 au 2026-12-25), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 0,96 | 1,06 | 1,16 | 1,23 | 1,34 | 1,45 |
| Moyenne simple des 6 modèles | 1,3 | 1,49 | 1,61 | 1,29 | 1,38 | 1,48 |
| Moyenne pondérée (réussite passée) | 1,27 | 1,46 | 1,58 | 1,24 | 1,35 | 1,45 |
| Moyenne corrigée des biais | 1,03 | 1,12 | 1,2 | 1,23 | 1,3 | 1,39 |
| Corrigée et pondérée | 1,01 | 1,1 | 1,19 | 1,19 | 1,29 | 1,37 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 83 % | 81 % | 79 % |
| Vote des modèles pondéré | 84 % | 82 % | 78 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.52, ECMWF 0.38, ECMWF IA 0.31, ICON 0.54, Met Office 0.40, GFS 0.32

