# Script de soutenance VisEauOise — 20 minutes

> **Auteurs** : Paloma Dalice BEYONGOL EMBONG & Arthur DES ROTOURS
> **MIR S8 — Géosciences et Environnement — UniLaSalle Beauvais — 2025-2026**
> **Directeur** : Hamilton ARAUJO — **Co-encadrants** : Jonathan FLINOIS, Pierre-Evan MEURANT, Réjanne LE BIVIC
>
> **Cible** : 20 min de présentation + 20 min de questions.
> **Calibrage** : ~3 000 mots à 150 mots/min. Phrases courtes. Pauses marquées.
> **Mode d'emploi** : à mémoriser dans les grandes lignes, pas à réciter mot pour mot. Italiques = directions de scène/posture.

---

## Slide 1 — Page de titre — 0:30

**[0:00 — 0:30]**

*[Saluer, attendre le silence, regard balayant la salle.]*

Bonjour à toutes et à tous. Merci de votre présence pour cette soutenance.

Nous allons vous présenter aujourd'hui le projet **VisEauOise** : un outil de prédiction multi-paramètres de la qualité des eaux de surface du Beauvaisis, fondé sur le Machine Learning et exclusivement alimenté par des données publiques.

Ce travail est notre Mémoire d'Initiation à la Recherche du semestre 8, réalisé à UniLaSalle Beauvais, en spécialité Géosciences et Environnement, sous la direction de Hamilton ARAUJO.

---

## Slide 2 — Sommaire — 0:30

**[0:30 — 1:00]**

L'exposé est structuré en quatre parties.

D'abord le **contexte scientifique** et nos objectifs.

Ensuite l'**acquisition et la préparation des données** : quatre sources publiques, fusionnées, compressées, enrichies.

La **troisième partie** est la plus dense techniquement : cinq modèles de Machine Learning entraînés et comparés, avec sélection automatique du meilleur.

Enfin l'**architecture logicielle et le dashboard interactif** qui restitue les prédictions.

Nous conclurons par un bilan honnête des limites et les perspectives.

---

# PARTIE 1 — CONTEXTE SCIENTIFIQUE & OBJECTIFS

## Slide 3 — Enjeux & cadre réglementaire — 1:30

**[1:00 — 2:30]**

Trois chiffres pour situer l'enjeu.

L'**OMS (2023)** estime que **2,2 milliards de personnes** dans le monde n'ont pas accès à une eau potable gérée de manière sécurisée.

À l'échelle européenne, **60 %** des masses d'eau de surface n'atteignent pas le **bon état écologique** fixé par la Directive Cadre sur l'Eau, alors même que cette directive est en vigueur depuis l'an 2000.

Et lorsqu'on examine les causes, on retrouve toujours les mêmes pressions : **nitrates** agricoles, **pesticides** des grandes cultures, **métaux lourds** d'origine industrielle, et désormais le **forçage climatique**.

Pour répondre à ces enjeux, le législateur européen a structuré un cadre articulé autour de la **DCE 2000/60/CE**, qui fixe un objectif de bon état chimique et écologique, classifié en **cinq classes de qualité** : très bonne, bonne, moyenne, médiocre, mauvaise. C'est cette grille qui sert de boussole à VisEauOise.

À côté de la DCE : la **Directive Nitrates**, la **Directive Eaux Résiduaires Urbaines**, le règlement **REACH**, et au niveau national le plan **Écophyto II+**.

Toutes ces réglementations partagent un point commun : elles imposent un **monitoring dense**, mais aucune n'organise l'**anticipation**. Or surveiller sans prédire, c'est constater l'évolution des pollutions sans pouvoir orienter l'action préventive. C'est précisément l'angle mort que VisEauOise vise à combler.

---

## Slide 4 — Le territoire : Beauvaisis — 1:00

**[2:30 — 3:30]**

Pourquoi le Beauvaisis ? Pour **quatre raisons**.

**Géographiquement**, nous avons centré l'analyse sur Beauvais — coordonnées 49,43° N, 2,08° E — avec un rayon de **40 km**. Ce périmètre couvre les vallées de l'Oise, du Thérain et de l'Avelon.

**Géologiquement**, le sous-sol est dominé par la **craie sénonienne**. Cet aquifère alimente l'eau potable de plus de 200 000 habitants. Sa caractéristique clé : il est **vulnérable** — la craie est fissurée, les infiltrations sont rapides, donc un polluant épandu en surface peut atteindre la nappe en quelques semaines à quelques mois.

**Sur le plan des pressions**, le territoire concentre tous les facteurs problématiques : agriculture intensive — céréales, betterave —, industrie agroalimentaire et papetière, urbanisation dense autour de l'A16 et de la N31.

Et surtout, ce qui a été décisif : la **densité de données**. Hub'Eau référence **143 stations** actives sur la zone, avec des chroniques remontant à 2006, donc **20 ans d'historique**. C'est suffisant pour faire du Machine Learning sérieux sans extrapolation hasardeuse.

---

## Slide 5 — Problématique & objectifs — 1:00

**[3:30 — 4:30]**

Notre problématique se formule ainsi :

> *Dans quelle mesure est-il possible, à partir des seules données publiques disponibles, de construire un outil reproductible et fiable de prédiction mensuelle multi-paramètres de la qualité des eaux à l'échelle d'un bassin français ?*

Quatre objectifs opérationnels en découlent.

**Premier — Centraliser** : agréger quatre sources publiques en un référentiel unique, le `master_table.csv`, couvrant 20 ans et 32 paramètres.

**Deuxième — Modéliser** : entraîner et comparer cinq familles d'algorithmes sur chaque combinaison station × paramètre, à 6 et 12 mois.

**Troisième — Qualifier** : associer à chaque prédiction un **indicateur de confiance explicite**, pour ne jamais masquer l'incertitude.

**Quatrième — Diffuser** : un dashboard HTML public et un code Python entièrement open-source.

*[Transition naturelle.]* Voyons maintenant comment ces données sont collectées et préparées.

---

# PARTIE 2 — ACQUISITION & PRÉPARATION DES DONNÉES

## Slide 6 — Une chaîne multi-sources — 1:15

**[4:30 — 5:45]**

Le défi initial : **aucune source unique** ne fournit toutes les variables nécessaires. Nous avons donc construit une chaîne mobilisant **quatre fournisseurs publics**.

**Hub'Eau** — l'API officielle d'Eaufrance, maintenue par l'OFB — fournit les mesures de qualité physico-chimique des eaux de surface. C'est la colonne vertébrale du projet.

**Open-Meteo** — une API climatique libre — fournit les données horaires de température, précipitations, humidité, vent et rayonnement solaire, agrégées au pas mensuel.

**ADES** — la banque BRGM des eaux souterraines — donne les niveaux piézométriques de l'aquifère de la craie. Variable importante : le niveau de la nappe conditionne la recharge des rivières et donc les transferts de polluants.

**Les couches SIG** — Sentinel-2 pour le NDVI, Copernicus CLC pour l'occupation des sols, BD Carthage pour le réseau hydrographique — apportent le contexte spatial autour de chaque station.

Toutes ces sources convergent vers un fichier unique, le `master_table.csv` : **30 254 mesures**, **environ 50 variables explicatives** par ligne.

---

## Slide 7 — Hub'Eau & contraintes techniques — 1:00

**[5:45 — 6:45]**

Zoomons sur **Hub'Eau**, qui a demandé le plus de travail technique.

Deux endpoints REST sont mobilisés : `/v2/qualite_rivieres/station_pc` pour lister les stations, `/v2/qualite_rivieres/analyse_pc` pour récupérer les analyses.

La principale contrainte : **une limite dure de 20 000 lignes par requête**. Pour la contourner, nous avons mis en place une **stratégie de pagination par fenêtres temporelles glissantes** — par tranches d'un an, puis d'un trimestre par bissection si la limite est atteinte. Chaque code HTTP est journalisé, l'avancement par station est tracé dans un fichier dédié, ce qui rend l'acquisition **resumable** : on peut interrompre et reprendre sans perte ni doublon.

Bilan : **6,1 millions de lignes brutes** — environ **17 Go** — récupérées sur 20 ans, pour 143 stations et 32 paramètres. Toutes archivées en CSV horodatés dans `data/raw/` pour garantir la traçabilité.

---

## Slide 8 — Compression & nettoyage — 1:15

**[6:45 — 8:00]**

Sur ces 17 Go bruts, le problème est massif : **redondance systématique**. Pour une même date et une même station, plusieurs analyses peuvent coexister — laboratoires différents, fractions analytiques différentes — eau brute, eau filtrée, sédiment —, unités parfois divergentes.

Notre stratégie de compression repose sur **cinq règles** appliquées séquentiellement.

**Première** : une **clé de dédoublonnage** unique — code station, code paramètre, date, fraction analysée.

**Deuxième** : pour chaque clé, **moyenne pondérée** par un indicateur de qualité analytique déclaré.

**Troisième** : **conversion vers une unité cible** par paramètre — par exemple les nitrates en mg/L, les pesticides en µg/L.

**Quatrième** : **imputation des valeurs sous seuil de détection** par la convention `0,5 × seuil` (Chapman, 1996).

**Cinquième** : **agrégation mensuelle** finale, pour homogénéiser des fréquences hétérogènes — journalières pour certaines stations, trimestrielles pour d'autres.

Résultat : on passe de **17 Go à 287 Mo**, soit **−98 %** de volume, sans perte d'information utile. Le jeu final compte **30 254 mesures** sur 1 119 combinaisons station × paramètre.

---

## Slide 9 — Feature engineering — 1:00

**[8:00 — 9:00]**

Une fois les données propres, il faut produire la **matrice exploitable** par les algorithmes : c'est le feature engineering. Environ **50 variables** par mesure, organisées en six familles.

**Variables de lag** : valeurs aux mois t-1, t-3, t-6, t-12. Elles capturent l'**inertie** naturelle des séries.

**Moyennes glissantes** sur 3, 6, 12 mois : tendance de fond, lissage du bruit.

**Variables temporelles** : mois, trimestre, année, et surtout un **encodage cyclique sin/cos** du mois, qui dit à l'algorithme que décembre et janvier sont proches — ce qu'un encodage numérique brut ne peut pas exprimer.

**Variables climatiques** : température, précipitations, anomalies par rapport à la **normale 1991-2020**, cumuls glissants.

**Variables contextuelles** : NDVI, % de surface agricole dans un buffer d'1 km, distance à la STEP la plus proche, et le **`current_level`** — niveau piézométrique. Pression anthropique et hydrogéologique.

**Variables stationnelles** : identifiant encodé, type de cours d'eau, latitude/longitude normalisées. Spécificités locales.

*[Transition.]* Avec cette matrice prête, nous entrons dans le cœur technique du projet.

---

# PARTIE 3 — MODÈLES DE MACHINE LEARNING

## Slide 10 — Stratégie multi-modèles — 1:00

**[9:00 — 10:00]**

Pourquoi cinq modèles plutôt qu'un seul ? Pour deux raisons.

**Théorique** : le **théorème du No Free Lunch** de Wolpert (1996) établit qu'**aucun algorithme n'est universellement meilleur** sur l'ensemble des problèmes possibles. La performance dépend du jeu de données. Comparer plusieurs algorithmes est donc la seule manière honnête de sélectionner.

**Empirique** : nos séries sont **extrêmement hétérogènes** — entre **8 et 240 points** selon la combinaison station × paramètre. Aucun modèle unique n'est performant sur l'ensemble du spectre.

Nous avons donc combiné **deux familles complémentaires**.

**Trois modèles globaux** — LightGBM, XGBoost, RandomForest — entraînés sur l'ensemble des stations en même temps, en utilisant les variables stationnelles comme feature. Ils **mutualisent l'information** : une station avec peu de données bénéficie de l'apprentissage réalisé sur les autres.

**Deux modèles locaux** — Prophet, SARIMA — entraînés indépendamment sur chaque couple station × paramètre. Ils **capturent finement** la saisonnalité et la tendance spécifiques à une série donnée.

---

## Slide 11 — Les trois modèles globaux — 1:30

**[10:00 — 11:30]**

**LightGBM** — Microsoft, 2017 — est un algorithme de gradient boosting qui fait croître les arbres **leaf-wise** : à chaque itération il développe la feuille la plus prometteuse, ce qui produit des arbres asymétriques et expressifs. Trois optimisations le rendent rapide : histogrammes pré-calculés, GOSS — sous-échantillonnage par gradient — et EFB — fusion de features mutuellement exclusives. Il gère nativement les valeurs manquantes et les variables catégorielles. Hyperparamètres : 300 arbres, learning rate 0,05, 31 feuilles, MAE comme métrique d'optimisation.

**XGBoost** — Tianqi Chen, 2014 — est l'autre référence du gradient boosting. Différence-clé : croissance **level-wise**, arbres équilibrés, et surtout **régularisation L1 et L2** explicite, optimisation du second ordre exploitant gradient et hessien. Plus robuste contre l'overfitting. Hyperparamètres : 300 arbres, learning rate 0,05, profondeur max 6, sous-échantillonnage 85 % lignes/colonnes, méthode `hist`, early stopping après 20 rounds.

**RandomForest** — Breiman, 2001 — est l'algorithme de bagging par excellence : N arbres entraînés **indépendamment** sur des échantillons bootstrap, puis **moyenne** des prédictions. À chaque split, sous-ensemble aléatoire des features pour décorréler les arbres. Pas de correction séquentielle — juste de la moyenne robuste. C'est notre **baseline solide**.

---

## Slide 12 — Les deux modèles locaux — 1:00

**[11:30 — 12:30]**

**Prophet** — Facebook, 2017 — est radicalement différent. C'est un **modèle additif décomposable** : `y(t) = g(t) + s(t) + h(t) + ε`, où `g(t)` est la tendance, `s(t)` la saisonnalité modélisée par des **séries de Fourier**, `h(t)` les effets d'événements ponctuels, et `ε` un bruit gaussien. L'estimation se fait par **inférence bayésienne via Stan**, ce qui fournit naturellement des **intervalles de confiance**. Robuste aux données manquantes, tolérant aux changements de régime, paramétrage intuitif. Précisément ce qu'il nous faut pour les séries Hub'Eau.

**SARIMA** — Box-Jenkins, 1970 — est le modèle économétrique classique : sept paramètres `(p,d,q)(P,D,Q,s)` pour les composantes non-saisonnière et saisonnière. Estimation par maximum de vraisemblance. Nous l'utilisons en `(1,1,1)(1,1,1,12)` pour des séries mensuelles. Il est retiré automatiquement si la série a moins de 24 points ou si l'estimation ne converge pas. **Rôle assumé de garde-fou** : tant qu'au moins un modèle moderne le bat, on a la preuve que ces modèles apportent une plus-value réelle.

---

## Slide 13 — Validation : backtest walk-forward — 1:15

**[12:30 — 13:45]**

Tous ces modèles doivent être évalués honnêtement. Et pour des séries temporelles, c'est délicat.

La cross-validation par random split est **inadaptée** : elle utiliserait des points du futur pour prédire le passé, ce qui n'a aucun sens en condition réelle.

Nous avons donc utilisé un **backtest walk-forward à trois plis**.

Principe : pour chaque pli, on **entraîne sur le passé**, on **teste sur le futur immédiat**. Pli 1 : entraînement sur les premiers 40 %, test sur les 10 % suivants. Pli 2 : entraînement sur les 50 %, test sur 10 %. Pli 3 : entraînement sur 60 %, test sur 10 %. **Simulation rigoureuse** de ce qu'aurait donné le modèle s'il avait été déployé en production à chaque date intermédiaire.

Métrique : **MAE** — Mean Absolute Error. Pourquoi MAE plutôt que RMSE ? D'abord parce qu'elle est **robuste aux outliers**. Ensuite parce qu'elle est **directement interprétable** dans l'unité du paramètre : MAE de 3 sur les nitrates signifie « erreur moyenne de 3 mg/L ». La MAE finale d'un modèle est la moyenne des trois plis.

---

## Slide 14 — Sélection automatique & résultats — 2:00

**[13:45 — 15:45]**

Pour **chaque combinaison station × paramètre**, on calcule la MAE des cinq modèles, et on retient celui à la **MAE la plus faible**. Sélection objective, automatique, sans intervention humaine subjective.

Une **marge de tolérance** de 0,97 est appliquée aux modèles locaux : Prophet ou SARIMA n'est retenu que s'il bat les modèles globaux d'au moins 3 %. Pourquoi ? Parce que les modèles locaux sont entraînés sur très peu de données — une seule station — et donc plus exposés au sur-apprentissage. Cette marge garantit qu'on ne les sélectionne que quand l'avantage est réellement significatif.

Bilan global : **1 119 modèles entraînés**, **5 595 backtests de base** — 1 119 × 5 — soit **16 785 entraînements** en comptant les trois plis.

Distribution des meilleurs modèles, très parlante :

- **RandomForest** : **462 cas — 41 %**
- **Prophet** : **312 cas — 28 %**
- **XGBoost** : **182 cas — 16 %**
- **LightGBM** : **163 cas — 15 %**
- **SARIMA** : **0 cas** — mais il a joué son rôle de garde-fou.

La dominance de RandomForest s'explique par sa **robustesse sur les séries courtes ou bruitées**, qui représentent une part importante de notre jeu — 41 % des séries ont moins de 36 points. Prophet domine sur les séries longues à forte saisonnalité — typiquement nitrates, conductivité, oxygène dissous.

À chaque prédiction est associé un **indicateur de confiance** = MAE / valeur moyenne. Trois classes :

- **Haute** : MAE/ȳ < 10 % → **388 séries (35 %)**
- **Moyenne** : 10-25 % → **271 séries (24 %)**
- **Faible** : ≥ 25 % → **460 séries (41 %)**

Ces 41 % en confiance faible sont un point que **nous assumons explicitement** : ils correspondent aux séries trop courtes, aux pesticides souvent sous seuil de détection, et à la variabilité intrinsèque de certains paramètres. Nous y reviendrons en conclusion.

---

## Slide 15 — Variables les plus influentes — 0:45

**[15:45 — 16:30]**

L'analyse d'importance des features fait ressortir cinq variables dominantes.

**`lag_1`** — valeur du mois précédent — pèse jusqu'à **95 %** : forte persistance temporelle attendue.

**`current_level`** — niveau piézométrique — **82 %** : validation empirique de l'intuition que la recharge de l'aquifère conditionne les transferts de polluants.

**`roll_12`** — moyenne glissante 12 mois — **70 %** : tendance saisonnière.

**Mois encodé sin/cos** — **50 %** : effet calendaire.

**Précipitations cumulées 3 mois** — **40 %** : forçage hydrologique de court terme.

Les variables SIG — NDVI, % agricole, distance STEP — pèsent moins en moyenne, mais contribuent significativement sur des paramètres spécifiques comme les pesticides et le phosphore.

*[Transition.]* Tout ce travail repose sur une architecture logicielle qu'il nous reste à présenter.

---

# PARTIE 4 — ARCHITECTURE LOGICIELLE & DASHBOARD

## Slide 16 — Pipeline & package Python — 1:15

**[16:30 — 17:45]**

Le projet repose sur **deux principes d'ingénierie**.

**Premier — configuration centralisée** dans `config.yaml` : huit sections — `paths`, `api`, `zone`, `temporal`, `meteo`, `ml`, `parametres`, `seuils`. **Aucun chemin, aucune URL, aucune valeur métier n'est codée en dur**. Tout est lu via une seule fonction : `viseauoise.config.load_config()`.

**Deuxième — package Python installable**, structuré en cinq modules : `viseauoise.config`, `viseauoise.acquisition`, `viseauoise.master`, `viseauoise.compression`, `viseauoise.ml`. Installation en une commande : `pip install -e .`, conforme au standard PEP 621.

Cette installation expose **huit entry points CLI** : `viseauoise-stations`, `viseauoise-analyses`, `viseauoise-meteo`, `viseauoise-master`, `viseauoise-master-fix`, `viseauoise-master-sig`, `viseauoise-compress`, `viseauoise-predict`. Chaque étape est **modulaire**, **idempotente**, **journalisée** dans `logs/`.

Une suite de **tests pytest** valide la configuration, le schéma JSON exporté et le scoring de qualité. Les random seeds sont fixés à 42 pour la **reproductibilité**.

Temps total d'exécution : **~2 à 3 heures** sur PC standard. Le poste dominant est le ML — environ 2 heures, principalement Prophet et SARIMA.

---

## Slide 17 — Dashboard interactif — 1:00

**[17:45 — 18:45]**

Pour rendre les résultats accessibles à un public élargi, nous avons développé un **dashboard HTML interactif**, organisé en quatre pages.

**`index.html`** : vue d'ensemble du Beauvaisis et chiffres-clés.

**`public.html`** : interface grand public, carte interactive Leaflet, code couleur DCE, fiches-stations.

**`analyse.html`** : vue scientifique. Pour chaque station × paramètre, l'historique mesuré, la prédiction du meilleur modèle, l'intervalle de confiance basse-haute, et les prédictions des autres modèles en surimpression.

**`methodologie.html`** : page pédagogique documentant la démarche.

Choix technique délibéré : **HTML, CSS, JavaScript pur**, sans framework lourd. Les données sont chargées depuis un fichier JSON statique de **9,6 Mo**. Cela rend le dashboard **hébergeable sur n'importe quel serveur statique** — y compris GitHub Pages —, sans serveur Python à maintenir.

Graphiques : **Chart.js**. Carte : **Leaflet** avec tuiles **OpenStreetMap**. Filtres par station, paramètre, horizon court — 6 mois — ou long — 12 mois. **Export CSV** des séries et prédictions.

---

## Slide 18 — Limites assumées — 1:00

**[18:45 — 19:45]**

Pour conclure, un bilan honnête. **Cinq limites** méritent d'être soulignées.

**Première** : **41 % des séries en confiance faible**. Chiffre élevé, expliqué par l'historique court de certaines stations et la part importante de pesticides sous seuil de détection.

**Deuxième** : nous n'intégrons **pas encore les débits hydrologiques**. Or le débit conditionne directement la dilution des polluants. C'est la principale limite identifiée.

**Troisième** : nos modèles **ne capturent pas les événements ponctuels** — rejets accidentels, crues exceptionnelles. Ils prédisent une dynamique moyenne, pas des chocs.

**Quatrième** : nous n'avons pas implémenté de **modèle d'ensemble** type stacking, qui combinerait les prédictions des cinq modèles pour gagner quelques pourcents de MAE.

**Cinquième** : pas de **validation externe par expert métier** — hydrologue d'agence de l'eau — dans le cadre temporel du MIR.

---

## Conclusion — Apports & perspectives — 1:00

**[19:45 — 20:30]**

*[Lever les yeux du support, parler à la salle.]*

En synthèse, ce que nous croyons avoir démontré, c'est qu'il est possible **d'industrialiser un pipeline de prédiction de la qualité de l'eau** avec des données publiques, du Python open-source, et cinq modèles ML comparés objectivement.

**Quatre apports** :

- Un **référentiel unifié** de 30 254 mesures × 50 variables sur 20 ans.
- Une **comparaison empirique** de 5 modèles sur 1 119 séries.
- Un **indicateur de confiance** explicite à trois niveaux.
- Un **dashboard public** et un **code open-source** réplicable.

**Perspectives priorisées** : intégrer les débits Hub'Eau Hydrométrie ; tester un modèle d'ensemble pondéré par MAE ; étendre à un autre bassin — Aisne, Somme — ; à plus long terme, coupler avec un modèle physique type SWAT ou MODFLOW, et passer en mode refresh mensuel automatisé.

Au-delà du résultat, ce projet est né d'un constat simple : **on dispose en France de données publiques d'une qualité exceptionnelle**, mais on en exploite encore très peu pour de la prédiction. La DCE impose un monitoring dense — elle ne dit rien de l'anticipation. Or anticiper, c'est pouvoir agir.

VisEauOise est une preuve de concept dans cette direction. Les outils sont là, les données sont là, et les modèles fonctionnent.

Nous vous remercions pour votre attention, et nous sommes maintenant disponibles pour vos questions.

*[Sourire, attendre les questions sans précipitation.]*

---

# Annexe A — Découpage temporel récapitulatif

| Bloc | Durée | Cumulé |
|---|---|---|
| Titre + Sommaire | 1:00 | 1:00 |
| Partie 1 — Contexte (3 slides) | 3:30 | 4:30 |
| Partie 2 — Données (4 slides) | 4:30 | 9:00 |
| Partie 3 — ML (6 slides) | 7:30 | 16:30 |
| Partie 4 — Architecture & dashboard (2 slides) | 2:15 | 18:45 |
| Limites + Conclusion | 1:45 | **20:30** |

Marge de manœuvre : ~30 secondes pour l'élasticité naturelle du débit.

---

# Annexe B — Slides à privilégier si on est coupé sur le timing

Si le jury demande de raccourcir, voici les **slides indispensables** dans l'ordre de priorité :

1. **Slide 5** — Problématique & objectifs (sans cela, le projet n'a pas de cap).
2. **Slide 10** — Stratégie multi-modèles (cœur du raisonnement scientifique).
3. **Slide 13** — Backtest walk-forward (rigueur méthodologique).
4. **Slide 14** — Résultats & confiance (les chiffres qui valent défense).
5. **Slide 18** — Limites assumées (auto-critique attendue par le jury).

Tout le reste peut être condensé ou sauté si nécessaire.

---

# Annexe C — Vocabulaire à articuler parfaitement

- **DCE** — Directive Cadre sur l'Eau (2000/60/CE).
- **MAE** — Mean Absolute Error — erreur absolue moyenne.
- **Walk-forward** — validation glissante respectant l'ordre temporel.
- **Gradient boosting** — entraînement séquentiel d'arbres correcteurs.
- **Bagging** — moyenne d'arbres indépendants entraînés sur bootstraps.
- **No Free Lunch** — aucun algorithme universellement meilleur (Wolpert, 1996).
- **Aquifère de la craie** — nappe principale du Beauvaisis, craie sénonienne.
- **NDVI** — Normalized Difference Vegetation Index — indice satellite de végétation.
- **SARIMA** — Seasonal AutoRegressive Integrated Moving Average.
- **Prophet** — modèle additif décomposable de Meta.
- **Feature engineering** — calcul de variables explicatives intermédiaires.

---

# Annexe D — Conseils de présentation

**Avant** : répéter au moins 3 fois debout, chronomètrer (viser 19 min en répétition pour avoir 1 min de marge), préparer un verre d'eau.

**Pendant** : regarder la salle (pas les slides ni les notes), marquer les transitions par une pause de 2-3 secondes, articuler les chiffres ("cent quarante-trois stations" et non "143" lu trop vite), ralentir sur les concepts clés (DCE, MAE, walk-forward).

**Si on vous coupe** : sauter aux slides 5, 10, 13, 14 et 18.

**Si une question vous déborde** : *"C'est une question intéressante. Pour y répondre complètement, j'aurais besoin de revenir sur tel point. Voici ce que je peux dire de manière certaine : […]"*.

*Fin du script.*
