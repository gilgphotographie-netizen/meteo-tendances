# Météo multi-modèles pour photographe - tendances à 1 et 4 mois

Gil Gautier ©2026 - tous droits réservés - www.gilgautier.com

Calcul des tendances météo (écarts à la normale de la température et de la pluie) affichées par l'outil « Météo multi-modèles pour photographe ». Les programmes tournent sur GitHub Actions.

- **Tendance 1 mois** : `cfs_tendance.py`, modèle américain CFSv2 (NOAA CPC), écarts hebdomadaires ; depuis le 05/12/2026, moyenne des 8 dernières prévisions quotidiennes (16 scénarios chacune), écart jour par jour lissé sur 7 jours et indices de circulation NAO et AO prévus par le NOAA (GEFS). Domaine public.
- **Tendance 4 mois** : `c3s_tendance.py`, prévisions saisonnières multi-modèles de Copernicus (C3S), écarts mensuels déjà corrigés des biais. Licence CC BY 4.0.
- **Normales 1991-2020** : `era5_normales.py`, réanalyse ERA5 de Copernicus (C3S), calculées une fois. Licence CC BY 4.0.
- **Neige au sol** : `neige_fr.py`, chaque jour, hauteur de neige totale mesurée par les postes de Météo-France des massifs (Alpes, Jura, Vosges, Pyrénées, Massif Central, Corse), données climatologiques de base horaires. Licence Ouverte 2.0.

La clé Copernicus est rangée dans les secrets du projet (`CDSAPI_KEY`) : elle n'est jamais écrite dans le code ni dans le journal.

Sources à citer : « Contient des informations modifiées du Copernicus Climate Change Service (C3S) » ; « NOAA Climate Prediction Center, CFSv2 » ; « Météo-France, données climatologiques de base (Licence Ouverte 2.0) ».
