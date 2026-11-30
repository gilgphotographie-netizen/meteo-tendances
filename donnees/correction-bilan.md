# Fiabiliser le consensus : bilan du 30/11/2026 (étape A, mesure seulement)

19 jours mesurés (2026-11-11 au 2026-11-29), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,09 | 1,23 | 1,41 | 1,07 | 1,22 | 1,35 |
| Moyenne simple des 6 modèles | 1,14 | 1,24 | 1,39 | 1,09 | 1,23 | 1,34 |
| Moyenne pondérée (réussite passée) | 1,07 | 1,22 | 1,38 | 1,06 | 1,2 | 1,33 |
| Moyenne corrigée des biais | 0,99 | 1,08 | 1,24 | 1,06 | 1,18 | 1,29 |
| Corrigée et pondérée | 0,95 | 1,06 | 1,23 | 1,04 | 1,15 | 1,28 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 79 % | 74 % | 75 % |
| Vote des modèles pondéré | 79 % | 76 % | 78 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.81, ECMWF 0.62, ECMWF IA 0.40, ICON 0.89, Met Office 0.72, GFS 0.43

