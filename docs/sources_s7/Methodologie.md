**Méthodologie --- Démarche étape par étape pour la récupération des
donnée**

**Objectif général**

L'objectif du projet VisEauOise est de construire une chaîne de
traitement reproductible permettant d'acquérir des données de qualité
d'eau sur le Beauvaisis, de les enrichir par des variables explicatives
météorologiques et spatiales (contexte SIG), puis de produire des
fichiers consolidés exploitables dans un dashboard et pour
l'analyse/modélisation.

La démarche est organisée en étapes logiques, avec une traçabilité
stricte des entrées/sorties : **sources externes → données brutes (raw)
→ données traitées (processed) → exports "dashboard-ready" (3 CSV)**.

**Étape 0 --- Mise en place du projet et de l'environnement**

Nous avons d'abord structuré le projet afin de garantir la
reproductibilité :

-   création d'une arborescence standardisée (data/raw, data/processed,
    src/acquisition, src/preprocessing, etc.) ;

-   mise en place d'un environnement Python compatible ArcGIS Pro 2.9
    (utilisé pour ArcPy et certains traitements SIG) ;

-   mise en place d'un mode d'exécution stable des scripts (lancement
    via l'environnement dédié), afin d'éviter les incohérences de
    versions Python/packages.

Cette étape permet de s'assurer que toute l'équipe exécute les mêmes
scripts avec les mêmes dépendances, et que les résultats sont
comparables et re-générables.

**Étape 1 --- Acquisition des données (API) et constitution des fichiers
bruts**

**1.1 Récupération des stations (Hub'Eau)**

Nous avons interrogé l'API Hub'Eau "Qualité des rivières" afin d'obtenir
la liste des stations situées dans la zone d'étude autour de Beauvais
(coordonnées + identifiants).\
**Sortie** : data/raw/stations_beauvaisis.csv

**1.2 Récupération des analyses de qualité d'eau (Hub'Eau)**

À partir des stations récupérées, nous avons téléchargé les analyses
physico-chimiques disponibles sur la période d'étude.\
L'acquisition a été conçue pour être robuste (pagination, reprises en
cas de coupure, découpage temporel si nécessaire), afin de garantir un
téléchargement complet et reproductible.\
**Sortie** : data/raw/analyses_beauvaisis.csv

**1.3 Récupération des données météorologiques (Open-Meteo)**

En parallèle, nous avons extrait des séries météorologiques journalières
(ex. précipitations et températures) via l'API Open-Meteo pour chaque
station (ou pour des coordonnées associées).\
**Sortie** : data/raw/meteo_openmeteo_daily.csv

**1.4 Contrôles qualité sur les données brutes**

Avant tout traitement, des vérifications de cohérence sont réalisées :

-   présence des colonnes attendues ;

-   cohérence des types (dates, numériques) ;

-   détection d'éventuelles valeurs manquantes ou aberrantes.

Ces contrôles permettent de sécuriser la suite du pipeline et d'éviter
de propager des erreurs dans les étapes ultérieures.

**Étape 2 --- Construction du contexte spatial (SIG) et export d'une
table de contexte**

La qualité d'eau dépend fortement du contexte du bassin versant
(occupation du sol, pente, géologie). Nous avons donc construit un jeu
de variables spatiales standardisées, calculées autour de chaque
station.

**2.1 Préparation SIG (ArcGIS Pro)**

Les stations ont été importées dans ArcGIS Pro sous forme de points,
reprojetées dans un système adapté (Lambert-93), puis entourées de
**buffers de 500 m** afin d'obtenir une zone d'influence comparable
entre stations.

**2.2 Occupation du sol (LULC, Living Atlas)**

Nous avons extrait une couche d'occupation du sol (résolution 10 m),
puis calculé, pour chaque buffer, les proportions (%) de classes LULC
(ex. cultures, urbain, forêt, etc.).\
Cela fournit un indicateur de pression anthropique autour des stations.

**2.3 Pente (DEM + Slope + Zonal Statistics)**

À partir d'un MNT (DEM), nous avons calculé une raster de pente, puis
extrait la pente moyenne par buffer.\
La pente est un indicateur de dynamique hydrologique (ruissellement,
rapidité de réponse aux pluies).

**2.4 Géologie (BRGM, Spatial Join)**

Nous avons intégré une couche géologique BRGM et associé à chaque
station la formation géologique intersectée.\
Cette variable permet de contextualiser le "fond naturel"
(minéralisation, signature géochimique) et de distinguer effets naturels
vs anthropiques.

**2.5 Fusion et export de la table contexte**

Les résultats SIG (LULC %, pente moyenne, géologie) sont ensuite
fusionnés dans une table unique par station.\
**Sortie** : data/processed/stations_context.csv

Cette table constitue le référentiel spatial stable du projet.

**Étape 3 --- Fusion globale (master table) : analyses + météo +
contexte**

Nous construisons ensuite une table "master" regroupant :

-   les mesures de qualité d'eau (Hub'Eau),

-   les variables météo (Open-Meteo),

-   le contexte spatial par station (SIG).

Les opérations réalisées incluent :

-   standardisation des identifiants station (format à 8 caractères) ;

-   normalisation des dates ;

-   conversion des champs numériques ;

-   agrégation en cas de doublons (ex. plusieurs mesures le même jour)
    selon une règle cohérente.

**Sortie** : data/processed/master_long.csv\
Cette table est la base centrale utilisée ensuite pour l'EDA, les
comparaisons et la modélisation.

**Étape 4 --- Exports "dashboard-ready" : production des 3 CSV finaux**

Pour permettre l'utilisation dans une interface (dashboard) et faciliter
les analyses, nous générons trois fichiers dédiés, plus simples et
optimisés pour le chargement/filtrage :

1.  **Table principale d'observations**\
    **Sortie** : dashboard_data/dashboard_master.csv\
    Contient les mesures (station, date, paramètre, valeur) et des
    champs dérivés utiles (année, mois, saison, etc.).

2.  **Référentiel stations + contexte**\
    **Sortie** : dashboard_data/dashboard_stations.csv\
    Contient coordonnées et variables contextuelles (LULC %, pente,
    géologie).

3.  **Table météo**\
    **Sortie** : dashboard_data/dashboard_weather.csv\
    Contient les variables météo agrégées/journalières exploitées pour
    comparaisons et interprétation.

Ces trois fichiers constituent les livrables finaux pour la
visualisation et l'exploitation.

**Conclusion --- Logique de la démarche**

La méthodologie suit une logique scientifique et technique cohérente :

-   les **mesures** décrivent l'état et la variabilité de la qualité
    d'eau,

-   la **météo** explique une part importante des variations
    temporelles,

-   le **SIG (LULC/pente/géologie)** explique les différences spatiales
    entre stations,

-   la table master et les exports finaux garantissent une exploitation
    simple, traçable et reproductible.

![Une image contenant texte, capture d'écran, Police, ligne Le contenu
généré par l'IA peut être incorrect.](media/image1.png){width="6.3in"
height="4.065277777777778in"}

![Une image contenant texte, capture d'écran, Police, nombre Le contenu
généré par l'IA peut être incorrect.](media/image2.png){width="6.3in"
height="4.065277777777778in"}
