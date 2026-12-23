# Fiabiliser le consensus : bilan du 23/12/2026 (étape A, mesure seulement)

42 jours mesurés (2026-11-11 au 2026-12-22), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,03 | 1,12 | 1,21 | 1,27 | 1,35 | 1,46 |
| Moyenne simple des 6 modèles | 1,36 | 1,52 | 1,63 | 1,3 | 1,35 | 1,46 |
| Moyenne pondérée (réussite passée) | 1,33 | 1,49 | 1,59 | 1,25 | 1,33 | 1,44 |
| Moyenne corrigée des biais | 1,09 | 1,16 | 1,25 | 1,25 | 1,28 | 1,39 |
| Corrigée et pondérée | 1,08 | 1,14 | 1,23 | 1,2 | 1,27 | 1,39 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 81 % | 81 % | 79 % |
| Vote des modèles pondéré | 82 % | 81 % | 78 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.52, ECMWF 0.38, ECMWF IA 0.31, ICON 0.54, Met Office 0.40, GFS 0.30

