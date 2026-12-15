# Fiabiliser le consensus : bilan du 15/12/2026 (étape A, mesure seulement)

33 jours mesurés (2026-11-11 au 2026-12-13), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,48 | 1,55 | 1,62 | 1,5 | 1,67 | 1,79 |
| Moyenne simple des 6 modèles | 1,64 | 1,76 | 1,85 | 1,53 | 1,65 | 1,76 |
| Moyenne pondérée (réussite passée) | 1,61 | 1,73 | 1,83 | 1,45 | 1,61 | 1,74 |
| Moyenne corrigée des biais | 1,51 | 1,61 | 1,69 | 1,42 | 1,56 | 1,7 |
| Corrigée et pondérée | 1,47 | 1,58 | 1,66 | 1,35 | 1,53 | 1,68 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 88 % | 87 % | 86 % |
| Vote des modèles pondéré | 89 % | 88 % | 86 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.52, ECMWF 0.41, ECMWF IA 0.30, ICON 0.57, Met Office 0.41, GFS 0.27

