# Fiabiliser le consensus : bilan du 22/12/2026 (étape A, mesure seulement)

41 jours mesurés (2026-11-11 au 2026-12-21), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,1 | 1,2 | 1,31 | 1,33 | 1,41 | 1,53 |
| Moyenne simple des 6 modèles | 1,42 | 1,58 | 1,7 | 1,36 | 1,41 | 1,52 |
| Moyenne pondérée (réussite passée) | 1,39 | 1,55 | 1,66 | 1,31 | 1,38 | 1,5 |
| Moyenne corrigée des biais | 1,17 | 1,24 | 1,34 | 1,27 | 1,31 | 1,43 |
| Corrigée et pondérée | 1,15 | 1,22 | 1,32 | 1,23 | 1,3 | 1,43 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 82 % | 82 % | 80 % |
| Vote des modèles pondéré | 83 % | 82 % | 79 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.51, ECMWF 0.38, ECMWF IA 0.30, ICON 0.53, Met Office 0.39, GFS 0.29

