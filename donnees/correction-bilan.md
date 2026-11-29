# Fiabiliser le consensus : bilan du 29/11/2026 (étape A, mesure seulement)

18 jours mesurés (2026-11-11 au 2026-11-28), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,06 | 1,21 | 1,33 | 1,02 | 1,17 | 1,35 |
| Moyenne simple des 6 modèles | 1,09 | 1,2 | 1,31 | 1,05 | 1,19 | 1,33 |
| Moyenne pondérée (réussite passée) | 1,02 | 1,16 | 1,29 | 1,02 | 1,17 | 1,32 |
| Moyenne corrigée des biais | 0,95 | 1,05 | 1,18 | 1,02 | 1,14 | 1,28 |
| Corrigée et pondérée | 0,91 | 1,02 | 1,17 | 1,0 | 1,13 | 1,28 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 79 % | 74 % | 74 % |
| Vote des modèles pondéré | 80 % | 76 % | 77 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.87, ECMWF 0.64, ECMWF IA 0.41, ICON 0.99, Met Office 0.75, GFS 0.42

