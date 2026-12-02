# Fiabiliser le consensus : bilan du 02/12/2026 (étape A, mesure seulement)

20 jours mesurés (2026-11-11 au 2026-11-30), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,07 | 1,22 | 1,4 | 1,08 | 1,23 | 1,36 |
| Moyenne simple des 6 modèles | 1,13 | 1,24 | 1,38 | 1,1 | 1,24 | 1,35 |
| Moyenne pondérée (réussite passée) | 1,07 | 1,21 | 1,37 | 1,07 | 1,21 | 1,33 |
| Moyenne corrigée des biais | 0,98 | 1,07 | 1,23 | 1,07 | 1,18 | 1,29 |
| Corrigée et pondérée | 0,94 | 1,05 | 1,22 | 1,04 | 1,16 | 1,29 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 78 % | 74 % | 74 % |
| Vote des modèles pondéré | 78 % | 76 % | 77 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.81, ECMWF 0.62, ECMWF IA 0.40, ICON 0.88, Met Office 0.72, GFS 0.42

