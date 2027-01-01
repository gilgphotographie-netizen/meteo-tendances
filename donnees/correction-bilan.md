# Fiabiliser le consensus : bilan du 01/01/2027 (étape A, mesure seulement)

51 jours mesurés (2026-11-11 au 2026-12-31), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 0,99 | 1,05 | 1,12 | 1,17 | 1,34 | 1,55 |
| Moyenne simple des 6 modèles | 1,22 | 1,41 | 1,53 | 1,25 | 1,37 | 1,59 |
| Moyenne pondérée (réussite passée) | 1,19 | 1,39 | 1,51 | 1,19 | 1,34 | 1,55 |
| Moyenne corrigée des biais | 0,97 | 1,06 | 1,12 | 1,15 | 1,25 | 1,44 |
| Corrigée et pondérée | 0,95 | 1,05 | 1,12 | 1,12 | 1,23 | 1,42 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 80 % | 78 % | 79 % |
| Vote des modèles pondéré | 81 % | 78 % | 79 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.53, ECMWF 0.37, ECMWF IA 0.31, ICON 0.54, Met Office 0.38, GFS 0.31

