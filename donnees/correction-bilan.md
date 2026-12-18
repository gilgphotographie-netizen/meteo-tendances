# Fiabiliser le consensus : bilan du 18/12/2026 (étape A, mesure seulement)

37 jours mesurés (2026-11-11 au 2026-12-17), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,49 | 1,55 | 1,65 | 1,46 | 1,58 | 1,71 |
| Moyenne simple des 6 modèles | 1,71 | 1,84 | 1,96 | 1,49 | 1,55 | 1,68 |
| Moyenne pondérée (réussite passée) | 1,68 | 1,81 | 1,93 | 1,42 | 1,52 | 1,66 |
| Moyenne corrigée des biais | 1,51 | 1,59 | 1,69 | 1,38 | 1,46 | 1,6 |
| Corrigée et pondérée | 1,48 | 1,56 | 1,67 | 1,32 | 1,44 | 1,59 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 88 % | 88 % | 86 % |
| Vote des modèles pondéré | 89 % | 88 % | 87 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.48, ECMWF 0.39, ECMWF IA 0.30, ICON 0.53, Met Office 0.38, GFS 0.28

