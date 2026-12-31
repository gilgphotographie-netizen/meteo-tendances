# Fiabiliser le consensus : bilan du 31/12/2026 (étape A, mesure seulement)

50 jours mesurés (2026-11-11 au 2026-12-30), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 0,98 | 1,05 | 1,15 | 1,2 | 1,34 | 1,59 |
| Moyenne simple des 6 modèles | 1,24 | 1,44 | 1,59 | 1,27 | 1,39 | 1,62 |
| Moyenne pondérée (réussite passée) | 1,21 | 1,41 | 1,57 | 1,22 | 1,35 | 1,59 |
| Moyenne corrigée des biais | 0,98 | 1,07 | 1,15 | 1,18 | 1,27 | 1,48 |
| Corrigée et pondérée | 0,96 | 1,06 | 1,15 | 1,15 | 1,25 | 1,46 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 80 % | 78 % | 77 % |
| Vote des modèles pondéré | 81 % | 79 % | 77 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.52, ECMWF 0.37, ECMWF IA 0.31, ICON 0.53, Met Office 0.38, GFS 0.30

