# Météo multi-modèles pour photographe - tendances à 1 et 2 mois

Gil Gautier ©2026 - tous droits réservés - www.gilgautier.com

Projet privé. Prototype du 27/11/2026 (point [237] de la todoliste abonnement) : produire nous-mêmes les tendances à 1 et 2 mois, sans la formule Professionnelle d'Open-Meteo.

- **Tendance 2 mois** : `c3s_tendance.py`, prévisions saisonnières multi-modèles de Copernicus (C3S), écarts à la normale de la température et de la pluie, déjà corrigés des biais. Licence CC BY 4.0 (usage commercial autorisé en citant la source).
- **Tendance 1 mois** : à venir (modèle américain CFSv2, domaine public).

Le programme tourne sur GitHub Actions, jamais sur le PC de Gil. Lancement : onglet « Actions », « Tendance 2 mois (Copernicus) », bouton « Run workflow ». Résultat : fichier `tendance-2mois` à télécharger en bas de la page de l'exécution.

La clé Copernicus est rangée par Gil dans le coffre du projet (Settings › Secrets and variables › Actions, secret `CDSAPI_KEY`). Elle n'est jamais écrite dans le code ni dans le journal.

Source à citer : « Contient des informations modifiées du Copernicus Climate Change Service (C3S) ».
