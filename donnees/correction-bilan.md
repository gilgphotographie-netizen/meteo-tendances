# Fiabiliser le consensus : bilan du 20/12/2026 (étape A, mesure seulement)

38 jours mesurés (2026-11-11 au 2026-12-18), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,43 | 1,49 | 1,62 | 1,46 | 1,57 | 1,7 |
| Moyenne simple des 6 modèles | 1,67 | 1,8 | 1,93 | 1,49 | 1,55 | 1,67 |
| Moyenne pondérée (réussite passée) | 1,64 | 1,77 | 1,9 | 1,43 | 1,52 | 1,65 |
| Moyenne corrigée des biais | 1,46 | 1,53 | 1,65 | 1,39 | 1,45 | 1,59 |
| Corrigée et pondérée | 1,44 | 1,5 | 1,62 | 1,34 | 1,44 | 1,58 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 86 % | 86 % | 83 % |
| Vote des modèles pondéré | 86 % | 86 % | 83 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.49, ECMWF 0.39, ECMWF IA 0.30, ICON 0.53, Met Office 0.39, GFS 0.29

