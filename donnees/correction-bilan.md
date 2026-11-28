# Fiabiliser le consensus : bilan du 28/11/2026 (étape A, mesure seulement)

17 jours mesurés (2026-11-11 au 2026-11-27), 14 derniers jours rejoués avec seulement ce qui était connu la veille. Apprentissage sur 30 jours glissants. Erreur moyenne en °C (plus petit = mieux).

| Méthode | Max J+1 | Max J+2 | Max J+3 | Min J+1 | Min J+2 | Min J+3 |
|---|---|---|---|---|---|---|
| Consensus actuel | 1,08 | 1,22 | 1,36 | 0,99 | 1,1 | 1,28 |
| Moyenne simple des 6 modèles | 1,11 | 1,21 | 1,32 | 1,02 | 1,12 | 1,26 |
| Moyenne pondérée (réussite passée) | 1,03 | 1,18 | 1,31 | 0,99 | 1,11 | 1,26 |
| Moyenne corrigée des biais | 0,97 | 1,08 | 1,21 | 1,0 | 1,09 | 1,23 |
| Corrigée et pondérée | 0,92 | 1,05 | 1,2 | 0,98 | 1,08 | 1,23 |

Pluie (au moins 1 mm) : jours justes

| Méthode | J+1 | J+2 | J+3 |
|---|---|---|---|
| Consensus actuel | 77 % | 72 % | 72 % |
| Vote des modèles pondéré | 78 % | 74 % | 75 % |

Poids de réussite à J+1 (maximales) : Météo-France 0.90, ECMWF 0.64, ECMWF IA 0.41, ICON 1.04, Met Office 0.76, GFS 0.41

