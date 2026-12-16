# Fiabiliser le consensus : bilan du 16/12/2026 (étape A, mesure seulement)

34 jours mesurés (2026-11-11 au 2026-12-14), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,45 | 1,52 | 1,59 | 1,47 | 1,63 | 1,78 |
| Moyenne simple des 6 modèles | 1,61 | 1,74 | 1,83 | 1,5 | 1,6 | 1,75 |
| Moyenne pondérée (réussite passée) | 1,58 | 1,71 | 1,8 | 1,42 | 1,57 | 1,73 |
| Moyenne corrigée des biais | 1,48 | 1,59 | 1,66 | 1,4 | 1,52 | 1,69 |
| Corrigée et pondérée | 1,45 | 1,56 | 1,63 | 1,33 | 1,49 | 1,67 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 86 % | 86 % | 85 % |
| Vote des modèles pondéré | 87 % | 87 % | 86 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.52, ECMWF 0.42, ECMWF IA 0.31, ICON 0.59, Met Office 0.42, GFS 0.28

