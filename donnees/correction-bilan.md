# Fiabiliser le consensus : bilan du 24/12/2026 (étape A, mesure seulement)

43 jours mesurés (2026-11-11 au 2026-12-23), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 0,96 | 1,05 | 1,17 | 1,25 | 1,32 | 1,42 |
| Moyenne simple des 6 modèles | 1,29 | 1,45 | 1,58 | 1,27 | 1,32 | 1,44 |
| Moyenne pondérée (réussite passée) | 1,26 | 1,42 | 1,56 | 1,23 | 1,3 | 1,41 |
| Moyenne corrigée des biais | 1,05 | 1,11 | 1,22 | 1,24 | 1,26 | 1,36 |
| Corrigée et pondérée | 1,03 | 1,09 | 1,2 | 1,19 | 1,25 | 1,36 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 79 % | 78 % | 76 % |
| Vote des modèles pondéré | 80 % | 78 % | 75 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.51, ECMWF 0.38, ECMWF IA 0.31, ICON 0.54, Met Office 0.40, GFS 0.30

