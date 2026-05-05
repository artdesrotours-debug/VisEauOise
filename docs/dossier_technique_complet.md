# Dossier technique complet — VisEauOise

> **Document de référence pour la soutenance MIR S8 (20 min + 20 min Q&R)**
>
> **Auteurs** : Paloma Dalice BEYONGOL EMBONG & Arthur DES ROTOURS
> **Directeur de mémoire** : Hamilton ARAUJO — UniLaSalle Beauvais
> **Co-encadrants** : Jonathan FLINOIS, Pierre-Evan MEURANT, Réjanne LE BIVIC
> **Année universitaire** : 2025-2026 — Spécialité Géosciences et Environnement
>
> **Objectif du document** : disposer d'un référentiel exhaustif permettant de répondre à toute question — technique, scientifique, méthodologique, ingénierielle, éthique — sur le projet pendant la phase de questions du jury.
>
> **Mode d'emploi** : non destiné à être lu intégralement à voix haute. À survoler à 100 % avant la soutenance, à relire en priorité sur les sections où l'on se sent fragile. La table des matières permet une consultation rapide pendant les Q&R.

---

# TABLE DES MATIÈRES

1. [Vue d'ensemble & chiffres-clés](#1-vue-densemble--chiffres-cles)
2. [Contexte scientifique & cadre réglementaire](#2-contexte-scientifique--cadre-reglementaire)
3. [Géologie & hydrogéologie du Beauvaisis](#3-geologie--hydrogeologie-du-beauvaisis)
4. [Pressions anthropiques](#4-pressions-anthropiques)
5. [Paramètres physico-chimiques retenus](#5-parametres-physico-chimiques-retenus)
6. [Sources de données — détails techniques](#6-sources-de-donnees--details-techniques)
7. [Architecture logicielle](#7-architecture-logicielle)
8. [Pipeline d'acquisition étape par étape](#8-pipeline-dacquisition)
9. [Compression & nettoyage](#9-compression--nettoyage)
10. [Feature engineering](#10-feature-engineering)
11. [Modèles ML — fondements mathématiques](#11-modeles-ml--fondements-mathematiques)
12. [Hyperparamètres & justifications](#12-hyperparametres--justifications)
13. [Validation — backtest walk-forward](#13-validation--backtest-walk-forward)
14. [Sélection automatique du meilleur modèle](#14-selection-automatique-du-meilleur-modele)
15. [Résultats détaillés par paramètre](#15-resultats-detailles-par-parametre)
16. [Dashboard interactif](#16-dashboard-interactif)
17. [Reproductibilité](#17-reproductibilite)
18. [Limites & biais](#18-limites--biais)
19. [Perspectives priorisées](#19-perspectives-priorisees)
20. [Q&R approfondi — questions techniques](#20-qr-approfondi--questions-techniques)
21. [Q&R approfondi — questions scientifiques](#21-qr-approfondi--questions-scientifiques)
22. [Q&R approfondi — questions critiques & pièges](#22-qr-approfondi--questions-critiques--pieges)
23. [Bibliographie clés](#23-bibliographie-cles)
24. [Glossaire étendu](#24-glossaire-etendu)
25. [Annexes — chiffres exhaustifs](#25-annexes--chiffres-exhaustifs)

---

# 1. VUE D'ENSEMBLE & CHIFFRES-CLÉS

## 1.1. Pitch en une phrase

VisEauOise est un pipeline open-source de **prédiction mensuelle multi-paramètres** de la qualité des eaux de surface d'un bassin français — le Beauvaisis — fondé sur **quatre sources de données publiques**, **cinq modèles de Machine Learning** comparés et sélectionnés automatiquement par **backtest walk-forward**, et restitué via un **dashboard HTML statique**.

## 1.2. Tableau des chiffres à mémoriser absolument

| Métrique | Valeur | Précision |
|---|---|---|
| Stations Hub'Eau retenues | **143** | actives 2006-2026, rayon 40 km |
| Paramètres physico-chimiques | **32** | sur 4 familles |
| Combinaisons station × paramètre modélisables | **1 119** | filtre ≥ 8 points mensuels |
| Mesures finales (après compression) | **30 254** | mensuelles, 2006-2026 |
| Volume brut | **17 Go** | 6 101 011 lignes Hub'Eau brutes |
| Volume compressé | **287 Mo** | analyses_slim.csv, 456 771 lignes |
| Réduction par compression | **−98 %** | sans perte d'information utile |
| Sources de données | **4** | Hub'Eau, Open-Meteo, ADES, SIG |
| Modèles ML comparés | **5** | 3 globaux + 2 locaux |
| Plis de backtest | **3** | walk-forward |
| Entraînements totaux | **16 785** | 1 119 × 5 × 3 |
| Backtests de base | **5 595** | 1 119 × 5 |
| Variables explicatives par mesure | **~50** | 6 familles |
| Frequence de prédiction | **mensuelle** | court 6 mois / long 12 mois |
| Historique exploité | **20 ans** | 2006-2026 |
| Rayon zone d'étude | **40 km** | autour de Beauvais (49,43° N — 2,08° E) |
| Random seed | **42** | tous les modèles ML |
| Best models | **RF 462 / Prophet 312 / XGB 182 / LGBM 163 / SARIMA 0** | sur 1 119 |
| Confiance | **Haute 388 / Moyenne 271 / Faible 460** | sur 1 119 |
| Pourcentage confiance | **35 % / 24 % / 41 %** | haute / moyenne / faible |
| Sortie JSON | **9,6 Mo** | predictions.json |
| Entry points CLI | **8** | viseauoise-{stations,...} |
| Temps d'exécution complet | **~2 à 3 h** | PC standard, ML = ~2 h |
| Population alimentée | **>200 000 habitants** | bassin Beauvaisis |
| Marge tolérance modèles locaux | **0,97** | global_margin |
| Encodage cyclique mois | **sin/cos** | 2π × mois / 12 |
| Buffer SIG autour stations | **1 km** | NDVI, % CLC, distance STEP |
| Maille Open-Meteo | **0,01° × 0,01°** | ≈ 1 km × 1 km, mutualisée |

## 1.3. Quatre objectifs opérationnels

- **O1 — Centraliser** : agréger 4 sources publiques en `master_table.csv` documenté et reproductible.
- **O2 — Modéliser** : 5 modèles ML × 1 119 séries × 2 horizons (6 / 12 mois).
- **O3 — Qualifier** : indicateur de confiance explicite à 3 niveaux par série.
- **O4 — Diffuser** : dashboard HTML public + code Python open-source.

## 1.4. Problématique formelle

> *Dans quelle mesure est-il possible, à partir des seules données publiques disponibles (Hub'Eau, Open-Meteo, ADES, SIG), de construire un outil reproductible et fiable de prédiction mensuelle multi-paramètres de la qualité des eaux de surface à l'échelle d'un bassin français, et quelles sont les performances, limites et conditions de validité d'une telle approche appliquée au Beauvaisis ?*

Trois sous-questions :

1. **Méthodologique** : comment fusionner 4 sources publiques hétérogènes en un référentiel ML-ready ?
2. **Algorithmique** : quels algorithmes offrent les meilleurs compromis performance / interprétabilité / robustesse sur séries courtes, bruitées et hétérogènes ?
3. **Opérationnelle** : comment qualifier et restituer la fiabilité aux utilisateurs finaux (scientifiques, agences, grand public) ?

---

# 2. CONTEXTE SCIENTIFIQUE & CADRE RÉGLEMENTAIRE

## 2.1. Enjeux globaux & européens

- **OMS, 2023** : 2,2 milliards de personnes sans accès à une eau potable gérée de manière sécurisée.
- **Commission européenne, 2021** : **60 %** des masses d'eau de surface européennes n'atteignent pas le bon état écologique.
- **Trois familles de pressions** : nitrates (engrais agricoles), pesticides (grandes cultures), métaux lourds + matières organiques (industrie + STEP).

## 2.2. Directive Cadre sur l'Eau (DCE 2000/60/CE)

Adoptée le 23 octobre 2000 par le Parlement européen et le Conseil. **Quatre innovations** :

1. **Concept de masse d'eau** comme unité élémentaire de gestion.
2. **Objectif de bon état** chimique + écologique à horizon 2015 (dérogations possibles jusqu'en 2027).
3. **Classification à 5 niveaux** : très bon / bon / moyen / médiocre / mauvais.
4. **Cycle de gestion sur 6 ans** (état des lieux → SDAGE → programme de mesures → rapportage).

**Bilan 2021** : ~40 % des masses d'eau de surface européennes au bon état. France : ~44 % en 2019 (OFB, 2020).

## 2.3. Directives filles & textes connexes

| Texte | Date | Objet |
|---|---|---|
| **Directive Nitrates** (91/676/CEE) | 1991 | Seuil 50 mg/L, zones vulnérables |
| **Directive ERU** (91/271/CEE) | 1991 | Traitement eaux résiduaires urbaines |
| **Directive 2008/105/CE** | 2008 | 45 substances prioritaires + NQE |
| **Règlement REACH** | 2006 | Enregistrement substances chimiques |
| **Plan Écophyto II+** (FR) | 2018 | −50 % usages pesticides à 2025 |
| **SDAGE Seine-Normandie 2022-2027** | 2022 | Plan de bassin applicable au Beauvaisis |

## 2.4. SEQ-Eau (Système d'Évaluation de la Qualité des eaux)

Antérieur à la DCE, développé par les Agences de l'eau dans les années 1990, **publié en 2003**. Il propose une évaluation par **altérations élémentaires** (matières organiques, azotées, phosphorées, etc.) en **5 classes** identifiées par code couleur :

- 🔵 Bleu — Très bonne qualité
- 🟢 Vert — Bonne
- 🟡 Jaune — Passable
- 🟠 Orange — Mauvaise
- 🔴 Rouge — Très mauvaise

Cette grille a servi de base aux seuils retenus dans `config.yaml` du projet (section `seuils`).

## 2.5. Angle mort réglementaire — la prédiction

Toutes ces réglementations imposent un **monitoring dense et homogène**. Aucune n'organise l'**anticipation**. C'est précisément l'écart que VisEauOise vise à combler. Le projet ne remplace pas le monitoring institutionnel : il le **complète** par une couche prédictive open-source.

---

# 3. GÉOLOGIE & HYDROGÉOLOGIE DU BEAUVAISIS

## 3.1. Cadre géologique régional

Le Beauvaisis appartient au **Nord-Ouest du Bassin parisien**, vaste cuvette sédimentaire mésozoïque-cénozoïque. Substratum dominant : **craie du Crétacé supérieur**, plus précisément **Turonien — Coniacien — Santonien**, regroupés sous le terme « aquifère de la craie ». Recouvertes localement par :

- **Tertiaires** : Thanétien, Yprésien (argiles, sables).
- **Quaternaires** : limons des plateaux (couverture pédologique agricole).

## 3.2. Aquifère de la craie

**Structure double** :

- **Porosité matricielle** : 20-40 % (forte capacité de stockage), mais perméabilité matricielle modeste.
- **Réseau de fissures et diaclases** : perméabilité effective dominante, ouverture maximale dans la zone d'oscillation de la nappe.

Cette double nature confère à l'aquifère :

- Une **réserve importante** (matrice).
- Une **transmissivité élevée** (fissures) → infiltrations rapides.

## 3.3. Vulnérabilité

**Reconnue par le BRGM** (BRGM, 2015) : les infiltrations à travers la zone non saturée (sols limoneux + craie fissurée) atteignent la zone saturée en **quelques semaines à quelques mois** selon la lame d'eau efficace.

**Conséquence directe** : les nitrates épandus au printemps sur cultures céréalières peuvent se retrouver dans la nappe dès l'automne suivant, et dans les cours d'eau au travers des résurgences. **C'est cette vitesse qui justifie l'intégration de la piézométrie ADES** comme variable prédictive (`current_level`).

## 3.4. Réseau hydrographique

Bassin de la Seine, trois cours d'eau principaux :

- **L'Oise** (ordre 5 Strahler) — affluent rive droite de la Seine, traverse la frange est.
- **Le Thérain** (ordre 4) — source à Ferrières-en-Bray (76), confluence avec l'Oise à Montataire (60), traverse Beauvais.
- **L'Avelon** — affluent du Thérain, draine le sud-ouest.

**Régime** : entièrement alimentés en étiage par les **résurgences de la craie**. Leur chimie porte donc la signature directe de la qualité de la nappe → cohérence avec l'approche multi-sources.

---

# 4. PRESSIONS ANTHROPIQUES

## 4.1. Pressions agricoles

**Picardie / Beauvaisis** : agriculture intensive de **grandes cultures** (blé, orge, betterave sucrière, maïs).

**Deux pressions majeures** :

1. **Apports azotés** : engrais minéraux (nitrate d'ammonium, urée) et organiques (effluents d'élevage). Fraction non assimilée → lessivage vers nappe puis cours d'eau.
2. **Traitements phytosanitaires** : herbicides, fongicides, insecticides. Molécules récurrentes en France (LOOS et al., 2009) :
   - **Atrazine** (interdite en 2003) — encore détectée par persistance.
   - **Diuron** (interdit en 2008) — idem.
   - **Isoproturon** (restreint en 2016).
   - **Glyphosate** + **AMPA** (métabolite majeur, plus persistant que la molécule mère).

## 4.2. Pressions industrielles & urbaines

- **Industries agroalimentaires** : sucrerie, laiteries.
- **Industrie papetière** : matières organiques + COT.
- **Chimique ponctuelle, automobile** (héritage).
- **Tissu urbain** : Beauvais ≈ 55 000 hab. Plusieurs **STEP** dont rejets traités vers le Thérain.

**Polluants rémanents post-traitement** :

- Phosphore.
- Micropolluants organiques (résidus médicaments, alkylphénols).
- Microplastiques (CITEPA, 2022).

## 4.3. Pressions climatiques

Trois leviers d'évolution (DELPLA et al., 2009) :

1. **Régimes de précipitations** (intensité, saisonnalité) → lessivage, MES.
2. **Températures air & eau** → solubilité O₂, cinétiques biogéochimiques, blooms algaux.
3. **Bilans hydriques** → recharge aquifère, débits d'étiage.

→ Justifie l'intégration systématique des variables Open-Meteo et des **anomalies vs normale 1991-2020**.

---

# 5. PARAMÈTRES PHYSICO-CHIMIQUES RETENUS

## 5.1. Vue synoptique — 32 paramètres en 4 familles

### 5.1.1. Physico-chimie générale (11 paramètres)

| Paramètre | Code SANDRE | Unité cible | Signification |
|---|---|---|---|
| Température eau | 1301 | °C | Cinétiques, solubilité O₂ |
| pH | 1302 | — | Spéciation NH₄/NH₃, PO₄ |
| Conductivité | 1303 | µS/cm | Minéralisation totale |
| Oxygène dissous | 1311 | mg/L | Vital pour faune |
| Saturation O₂ | 1312 | % | Indicateur normalisé |
| MES | 1305 | mg/L | Matières en suspension |
| Turbidité | 6027 | NTU | Liée aux MES |
| DBO5 | 1313 | mg/L | Demande Biochimique en O₂ (5 jours) |
| DCO | 1314 | mg/L | Demande Chimique en O₂ |
| Carbone organique | 1841 | mg/L | COT |
| Chlorures | 1295 | mg/L | Salinité, contamination saline |

### 5.1.2. Nutriments (6 paramètres)

| Paramètre | Code | Unité | Source dominante |
|---|---|---|---|
| Nitrates | 1340 | mg/L | Engrais agricoles, lessivage |
| Nitrites | — | mg/L | Étape transitoire de la nitrification |
| Ammonium | 1335 | mg/L | Rejets STEP, élevage |
| Orthophosphates | 1350 | mg/L | Engrais phosphatés, STEP |
| Phosphore total | 1319 | mg/L | Eutrophisation |
| Azote Kjeldahl | 1339 | mg/L | Azote organique + ammoniacal |
| Sulfates | 1338 | mg/L | Géologie + précipitations atmo |

### 5.1.3. Métaux lourds (8 paramètres)

| Paramètre | Code | Unité | Source dominante |
|---|---|---|---|
| Plomb | 1382 | µg/L | Pollution historique, ruissellement |
| Cadmium | 1389 | µg/L | Industrie, engrais phosphatés |
| Mercure | 1384 | µg/L | Industrie, atmo |
| Arsenic | 1395 | µg/L | Géologie, industrie |
| Chrome | 1386 | µg/L | Industrie métallurgique |
| Cuivre | 1392 | µg/L | Bouillie bordelaise, ruissellement urbain |
| Nickel | 1391 | µg/L | Industrie |
| Zinc | 1393 | µg/L | Galvanisation, ruissellement |

### 5.1.4. Pesticides (7 paramètres)

| Paramètre | Code | Statut | Particularité |
|---|---|---|---|
| Atrazine | 1506 | Interdit 2003 | Persistance >10 ans |
| Diuron | 1263 | Interdit 2008 | Persistance |
| Isoproturon | 1214 | Restreint 2016 | Herbicide céréales |
| Glyphosate | 1107 | Autorisé | Le plus utilisé |
| AMPA | 1108 | Métabolite | Plus persistant que glyphosate |
| Métolachlore | 1141 | Autorisé | Herbicide maïs/betterave |
| Chlortoluron | 1130 | Autorisé | Herbicide céréales |

## 5.2. Seuils DCE (5 classes) — extraits config.yaml

```yaml
Nitrates:           {vals: [10, 25, 50, 100], inv: false}    # mg/L
Orthophosphates:    {vals: [0.05, 0.1, 0.5, 1], inv: false}  # mg/L
Oxygene_dissous:    {vals: [9, 7, 5, 3], inv: true}          # mg/L (inversé)
pH:                 {vals: null, inv: ph}                     # cas spécial 6.5-8.5
Plomb:              {vals: [5, 7.2, 14, 72], inv: false}     # µg/L
Glyphosate:         {vals: [0.05, 0.1, 0.5, 2], inv: false}  # µg/L
Atrazine:           {vals: [0.03, 0.1, 0.6, 2], inv: false}  # µg/L
```

`inv: true` → un seuil élevé = bonne qualité (cas O₂ et saturation O₂).
`inv: ph` → mode bivalent : qualité décroît si on s'éloigne de 7,5-8 dans les deux sens.

## 5.3. Pourquoi 32 paramètres — pas plus, pas moins ?

- **Plus** = inclure des paramètres avec **trop peu de mesures** (certains pesticides exotiques < 50 points sur 20 ans, impossibles à modéliser statistiquement).
- **Moins** = négliger des polluants prioritaires au sens DCE.
- **Compromis retenu** : les 32 les mieux suivis sur Hub'Eau, couvrant les 4 familles de pression.

---

# 6. SOURCES DE DONNÉES — DÉTAILS TECHNIQUES

## 6.1. Hub'Eau / Eaufrance

**Description** : portail d'API ouvertes maintenu par l'Office Français de la Biodiversité (OFB) dans le système d'information Eaufrance, agrégeant les données des 6 Agences de l'eau, des services de l'État (DREAL, DDT) et du BRGM, selon les standards SANDRE.

**API utilisées** :

| Endpoint | Usage | Paramètres clés |
|---|---|---|
| `/v2/qualite_rivieres/station_pc` | Liste stations | `code_departement`, `latitude`, `longitude`, `distance` |
| `/v2/qualite_rivieres/analyse_pc` | Analyses physico-chimiques | `code_station`, `date_debut_prelevement`, `date_fin_prelevement`, `code_parametre` |
| `/v1/qualite_nappes/analyses` (ADES) | Analyses eaux souterraines | `code_bss`, idem |

**Format** : JSON, pagination cursor-based.

**Limite dure** : **20 000 lignes par requête**. Stratégie : pagination par fenêtres temporelles glissantes, bissection si dépassement (cf. § 8.2).

**Granularité temporelle** : variable selon stations (journalier en alerte, trimestriel pour la majorité, mensuel-annuel pour métaux/pesticides).

**Qualité analytique** : laboratoires accrédités COFRAC.

## 6.2. Open-Meteo

**Description** : initiative open-source (OPEN-METEO, 2023) exposant une API climatique gratuite agrégeant ERA5 (ECMWF), Météo France AROME et produits régionaux.

**Endpoint** : `https://archive-api.open-meteo.com/v1/archive`

**Variables horaires collectées** :

- Température air à 2 m (max, min, moyenne).
- Précipitations cumulées.
- Humidité relative.
- Vitesse du vent à 10 m.
- Rayonnement solaire (`shortwave_radiation_sum`).

**Couverture** :

- Historique : depuis 1940.
- Résolution spatiale : ~11 km (réanalyse).
- Pas de temps : horaire.

**Stratégie** : zone maillée en cellules de **0,01° × 0,01°** (≈ 1 km × 1 km). Chaque station est rattachée à sa cellule. Requêtes mutualisées par cellule, mises en cache dans `meteo_zones_cache.csv`. Agrégation horaire → mensuelle.

**Variables dérivées calculées** :

- **Cumuls glissants** sur 3, 6, 12 mois → mémoire hydrologique.
- **Anomalies vs normale 1991-2020** → années atypiques.
- **Moyennes & extrêmes mensuels**.

**Volume final** : 413 200 lignes mensuelles dans `meteo_stations.csv`.

**Pourquoi Open-Meteo plutôt que Météo France ?**

- Gratuit, sans clé d'authentification.
- Intègre les modèles ECMWF + Météo France AROME (même physique sous-jacente).
- 80 ans d'historique + prévisions à 16 jours.
- Reproductibilité du pipeline garantie sans configuration de credentials.

## 6.3. ADES (BRGM)

**Description** : Accès aux Données sur les Eaux Souterraines (BAULT et FOLLET, 2007 ; COMBE, 2011). Banque nationale française pour piézométrie + qualité eaux souterraines, opérée par le BRGM.

**Accès** : via Hub'Eau, endpoint `/v1/qualite_nappes/analyses`.

**Donnée extraite pour VisEauOise** : niveau piézométrique en mètres NGF, à pas hebdomadaire-mensuel.

**Méthode d'intégration** :

1. Pour chaque station qualité Hub'Eau, identifier la station ADES la plus proche (< 10 km).
2. Calculer la moyenne mensuelle du niveau de la nappe.
3. Joindre comme variable `current_level` dans `master_table`.

**Justification scientifique** : la recharge de l'aquifère conditionne directement les transferts de polluants vers les rivières. Une nappe qui monte = lessivage récent + transferts imminents (cf. § 3.3).

## 6.4. Données SIG

### 6.4.1. Sentinel-2 — NDVI / NDWI

**Source** : ESA / Copernicus, produits L2A (réflectance de surface corrigée atmosphériquement).

**Bandes utilisées** :

- B03 (vert) — λ 560 nm
- B04 (rouge) — λ 665 nm
- B08 (proche infrarouge) — λ 842 nm

**Indices calculés** :

```
NDVI = (B08 − B04) / (B08 + B04)    [activité végétale]
NDWI = (B03 − B08) / (B03 + B08)    [présence d'eau libre]
```

**Traitement** : ArcGIS Pro, buffer **1 km** autour de chaque station, moyennage à pas mensuel.

### 6.4.2. Copernicus CLC 2018

**Source** : Corine Land Cover 2018 (COPERNICUS, 2018).

**Échelle** : 1/100 000ᵉ.

**Nomenclature** : 44 classes, regroupées au niveau 1 en 4 grandes classes :

- Surfaces agricoles
- Forêts et milieux semi-naturels
- Territoires artificialisés (urbain)
- Surfaces en eau

**Variable produite** : pourcentage de chaque classe dans un buffer 1 km autour de chaque station.

### 6.4.3. BD Carthage

**Source** : IGN, 2020 — référentiel hydrographique français à 1/50 000ᵉ.

**Usages** :

- Positionnement précis du réseau hydrographique.
- Recensement des STEP.
- Calcul de **distance euclidienne à la STEP la plus proche** pour chaque station.

### 6.4.4. Pipeline SIG → master_table

Tout le traitement SIG est consolidé dans `data/processed/stations_context.csv` puis intégré au master_table par le script `04c_integrer_sig_master.py` (entry point `viseauoise-master-sig`).

---

# 7. ARCHITECTURE LOGICIELLE

## 7.1. Structure du package Python

```
viseauoise/
├── __init__.py
├── config.py                      # Chargement config.yaml (load_config)
├── compression.py                 # Logique compression analyses
├── acquisition/
│   ├── __init__.py
│   ├── stations.py                # 01 — récup stations Hub'Eau
│   ├── analyses.py                # 02 — récup analyses Hub'Eau
│   └── meteo.py                   # 03 — récup Open-Meteo
├── master/
│   ├── __init__.py
│   ├── build.py                   # 04 — construction master
│   ├── correct.py                 # 04b — corrections
│   └── sig_integration.py         # 04c — intégration SIG
├── ml/
│   ├── __init__.py
│   ├── config.py                  # Config ML spécifique
│   ├── data_loader.py             # Chargement master + filtrage
│   ├── features.py                # Feature engineering
│   ├── models_global.py           # LightGBM, XGBoost, RF
│   ├── models_local.py            # Prophet, SARIMA
│   ├── pipeline.py                # Orchestration ML complète
│   ├── output.py                  # Sérialisation predictions.json
│   └── quality.py                 # Indicateur de confiance
└── dashboard/
    ├── __init__.py
    └── export_config.py           # Export config UI vers JSON
```

## 7.2. Configuration centralisée

**Fichier** : `config.yaml` (>200 lignes, environ 350 directives).

**8 sections** :

| Section | Contenu |
|---|---|
| `paths` | Tous les chemins du projet (data, logs, outputs) |
| `api` | URLs des sources Hub'Eau, ADES, Open-Meteo |
| `zone` | Centre (49,4295° N — 2,0807° E), rayon 40 km, dpts |
| `temporal` | Annees début/fin (2006-2027) |
| `meteo` | Paramètres acquisition Open-Meteo |
| `ml` | Hyperparamètres ML, horizons, marges |
| `parametres` | Mapping code SANDRE → label (32 paramètres) |
| `seuils` | Grille DCE 5 classes par paramètre |

**Principe absolu** : aucune valeur métier ne doit être codée en dur dans le code Python. Tout passe par `config.yaml`. Une seule fonction de chargement : `viseauoise.config.load_config()`.

**Format YAML choisi pour 4 raisons** :

1. Lisible par un non-développeur.
2. Supporte les commentaires (≠ JSON).
3. Listes/dictionnaires imbriqués bien gérés.
4. Standard DevOps.

## 7.3. Entry points CLI (8 commandes)

Définis dans `pyproject.toml` (PEP 621) :

```toml
[project.scripts]
viseauoise-stations    = "viseauoise.acquisition.stations:main"
viseauoise-analyses    = "viseauoise.acquisition.analyses:main"
viseauoise-meteo       = "viseauoise.acquisition.meteo:main"
viseauoise-master      = "viseauoise.master.build:main"
viseauoise-master-fix  = "viseauoise.master.correct:main"
viseauoise-master-sig  = "viseauoise.master.sig_integration:main"
viseauoise-compress    = "viseauoise.compression:main"
viseauoise-predict     = "viseauoise.ml.pipeline:main"
```

**Installation** : `pip install -e .` → toutes les commandes deviennent globalement accessibles.

## 7.4. Compatibilité ascendante

Les anciens scripts numérotés `scripts/0X_*.py` sont préservés comme **wrappers fins** des entry points modernes. Cela garantit :

- Reproductibilité des résultats anciens.
- Migration douce de la documentation.
- Aucune rupture pour les utilisateurs externes.

## 7.5. Dépendances

```toml
[project]
dependencies = [
  "numpy>=1.26",
  "pandas>=2.2",
  "requests>=2.32",
  "pyyaml>=6.0",
  "joblib>=1.4",
  "scipy>=1.13",
  "tqdm>=4.66",
]

[project.optional-dependencies]
ml = [
  "scikit-learn>=1.5",
  "lightgbm>=4.5",
  "xgboost>=2.1",
  "prophet>=1.1",
  "statsmodels>=0.14",
]
dev = [
  "pytest>=8.3",
]
```

Versions épinglées par minor → reproductibilité tout en restant compatible avec les patchs sécurité.

## 7.6. Tests unitaires

**Trois fichiers `tests/`** :

- `test_config.py` — vérifie schéma & cohérence du YAML.
- `test_predictions_schema.py` — valide le format JSON des prédictions exportées.
- `test_qualite.py` — vérifie le scoring DCE 5 classes.

**Lancement** : `pytest -v` depuis la racine.

**Limites** : pas de tests d'intégration sur APIs externes (dépendance réseau). Couverture extensible en perspective.

## 7.7. Logging

Configuration uniforme dans `config.yaml` :

```yaml
logging:
  level: INFO
  format: "%(asctime)s [%(levelname)s] %(message)s"
  datefmt: "%H:%M:%S"
```

Trois fichiers de logs principaux :

- `data/raw/acquisition.log` — codes HTTP, volumes Hub'Eau.
- `data/processed/predictions.log` — runs ML, MAE, durée.
- `data/raw/progression_*.csv` — état d'avancement (resumable).

## 7.8. Trois principes d'ingénierie

1. **Une étape = un module Python**, **idempotent** (rejouable sans casser l'état), **journalisé**.
2. **Configuration centralisée** sans chemin codé en dur.
3. **Package installable** PEP 621 + entry points CLI.

---

# 8. PIPELINE D'ACQUISITION

## 8.1. Vue d'ensemble — 6 étapes modulaires

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ 01 stations  │→ │ 02 analyses  │→ │ 03 météo     │
└──────────────┘  └──────────────┘  └──────────────┘
                                            ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ 06 ML        │← │ 05 compress  │← │ 04 master    │
│ predictions  │  │ analyses     │  │ + 04b/04c    │
└──────────────┘  └──────────────┘  └──────────────┘
```

## 8.2. Étape 01 — Stations Hub'Eau

**Script** : `viseauoise/acquisition/stations.py` — entry point `viseauoise-stations`.

**Logique** :

1. Lecture config (centre, rayon, dpts).
2. Requête `/v2/qualite_rivieres/station_pc` avec filtres lat/lon/rayon/dpt.
3. Sortie : `data/raw/stations_beauvaisis.csv` (143 stations sélectionnées sur 192 identifiées).

**Critères de retenue** : stations actives 2006-2026 dans le rayon 40 km.

## 8.3. Étape 02 — Analyses Hub'Eau

**Script** : `viseauoise/acquisition/analyses.py` — entry point `viseauoise-analyses`.

**Logique** :

1. Pour chaque station, pour chaque paramètre cible.
2. Pagination par fenêtres temporelles glissantes (1 an, puis trimestre, puis mois si limite atteinte).
3. Mécanisme de **bissection** : si une fenêtre dépasse 20 000 lignes, on la coupe en deux.
4. **Retry exponentiel** : 3 tentatives en cas d'erreur HTTP 5xx ou timeout.
5. Journalisation chaque code HTTP dans `acquisition.log`.
6. Tracking par station dans `progression_analyses.csv` (resumable).
7. Sortie : `data/raw/analyses_beauvaisis.csv` (6 101 011 lignes brutes).

**Volume brut** : ~17 Go.

## 8.4. Étape 03 — Météo Open-Meteo

**Script** : `viseauoise/acquisition/meteo.py` — entry point `viseauoise-meteo`.

**Logique** :

1. Maillage zone en cellules 0,01° × 0,01° (≈ 1 km).
2. Rattachement de chaque station à sa cellule.
3. Requêtes mutualisées par cellule (cache `meteo_zones_cache.csv`).
4. Variables horaires → agrégation mensuelle.
5. Calcul cumuls glissants 3 / 6 / 12 mois.
6. Calcul anomalies vs normale 1991-2020.
7. Sortie : `data/raw/meteo_stations.csv` (413 200 lignes).

**Optimisations** :

- `request_sleep_s: 1.2` entre requêtes (politesse API).
- `max_retries: 3`.
- Cache deduplique automatiquement les cellules partagées par plusieurs stations.

## 8.5. Étape 04 — Construction master_table

**Script** : `viseauoise/master/build.py` — entry point `viseauoise-master`.

**Logique de jointure** :

1. `stations_beauvaisis.csv` × `analyses_slim.csv` sur `code_station`.
2. Jointure sur `meteo_stations.csv` sur `(code_station, année, mois)`.
3. Jointure sur `stations_context.csv` (variables SIG + piézométrie) sur `code_station`.
4. Ajout variables temporelles dérivées : année, mois, trimestre, saison.

**Sortie** : `data/processed/master_table.csv` — **30 254 lignes × 34 colonnes**.

## 8.6. Étape 04b — Corrections ponctuelles

**Script** : `viseauoise/master/correct.py` — entry point `viseauoise-master-fix`.

**Corrections appliquées** :

- Fautes de frappe documentées sur unités (mg vs µg, NO₃ vs N-NO₃).
- Cohérence temporelle (dates aberrantes filtrées).
- Imputation des stations sans piézométrie proche : valeur moyenne régionale.

## 8.7. Étape 04c — Intégration SIG

**Script** : `viseauoise/master/sig_integration.py` — entry point `viseauoise-master-sig`.

Joint au master_table les variables SIG calculées indépendamment dans ArcGIS Pro :

- NDVI / NDWI mensuels (Sentinel-2).
- % surface agricole / urbain / forêt / eau (CLC 2018).
- Distance euclidienne STEP la plus proche (BD Carthage).

---

# 9. COMPRESSION & NETTOYAGE

## 9.1. Problème

6,1 millions de lignes brutes contenant **3 sources de redondance** :

1. **Doublons temporels** : plusieurs analyses pour même station × paramètre × date.
2. **Variabilité analytique** : laboratoires différents, fractions différentes (eau brute / filtrée / sédiment).
3. **Hétérogénéité d'unités** : nitrates en mg(NO₃)/L vs mg(N-NO₃)/L, etc.

## 9.2. Algorithme — 5 règles séquentielles

**Script** : `viseauoise/compression.py` — entry point `viseauoise-compress`.

### Règle 1 — Clé de déduplication

Tuple unique : `(code_station, code_parametre, date_prelevement, code_fraction)`.

### Règle 2 — Imputation valeurs sous seuil de détection

Convention chimique standard (CHAPMAN, 1996) :

```
si valeur < seuil_detection alors valeur ← 0,5 × seuil_detection
```

**Justification** : impose un comportement déterministe au lieu d'un NaN qui exclurait artificiellement la mesure.

### Règle 3 — Moyenne pondérée par qualité analytique

Pour chaque clé, agrégation des doublons par moyenne pondérée par un indicateur de qualité analytique (quand disponible), sinon moyenne simple.

### Règle 4 — Conversion unité cible

Chaque paramètre a une unité cible définie dans `config.yaml`. Fonctions de conversion implémentées pour :

- mg(NO₃)/L → mg/L direct.
- mg(N-NO₃)/L → multiplier par 4,427 (rapport masses molaires NO₃/N).
- µg/L ↔ mg/L par facteur 1 000.

### Règle 5 — Agrégation mensuelle finale

Toutes les mesures du même mois calendaire moyennées en une valeur unique.

## 9.3. Résultats

- **Entrée** : 6 101 011 lignes brutes (~17 Go).
- **Sortie** : `analyses_slim.csv` — **456 771 lignes** (~287 Mo).
- **Réduction** : −98 % en volume.
- **Master final** : 30 254 mesures station × paramètre × mois.

## 9.4. Format de stockage

- CSV pour interopérabilité.
- Possibilité d'export Parquet + zstd pour archivage compact (mentionné dans la vidéo, non implémenté en prod).

---

# 10. FEATURE ENGINEERING

## 10.1. Vue d'ensemble — ~50 variables en 6 familles

**Module** : `viseauoise/ml/features.py`.

| Famille | Nombre | Exemples |
|---|---|---|
| 1. Lags | 4 | `lag_1`, `lag_3`, `lag_6`, `lag_12` |
| 2. Moyennes glissantes | 3 | `roll_3`, `roll_6`, `roll_12` |
| 3. Variables temporelles | 6 | `année`, `mois`, `trimestre`, `saison`, `mois_sin`, `mois_cos` |
| 4. Variables climatiques | ~15 | `temp_moy`, `precip_cum_3m`, `temp_anomalie_30y`… |
| 5. Variables contextuelles SIG | ~10 | `ndvi`, `ndwi`, `pct_agricole`, `pct_urbain`, `dist_step`, `current_level`, `pente`, `rugosité`, `geol_dom` |
| 6. Variables stationnelles | ~5 | `station_id_encoded`, `type_cours_eau`, `lat_norm`, `lon_norm` |

## 10.2. Détail famille 1 — Lags

```python
df[f'lag_{n}'] = df.groupby(['code_station', 'code_parametre'])['valeur'].shift(n)
```

**Choix des lags** : 1, 3, 6, 12 mois — couvrant immédiat, trimestriel, semestriel, annuel.

**Justification** :

- `lag_1` capture la persistance forte (mois précédent = meilleur prédicteur).
- `lag_3` capture la dynamique trimestrielle (saison).
- `lag_6` capture la dynamique semestrielle (été ↔ hiver).
- `lag_12` capture la **mémoire annuelle** stricte.

**Risque** : `lag_1` peut écraser les autres signaux (importance >95 %). Compensation par features non-redondantes (météo, SIG, piézométrie).

## 10.3. Détail famille 2 — Moyennes glissantes

```python
df[f'roll_{n}'] = df.groupby(['code_station', 'code_parametre'])['valeur'] \
                    .transform(lambda x: x.rolling(window=n, min_periods=1).mean())
```

**Effet** : lissage du bruit, capture de la tendance de fond.
**Particularité `roll_12`** : capture une saisonnalité annuelle complète.

## 10.4. Détail famille 3 — Encodage cyclique

**Problème** : un mois encodé numériquement (1-12) place décembre (12) loin de janvier (1), alors qu'ils sont adjacents dans le cycle.

**Solution** : encodage trigonométrique :

```python
df['mois_sin'] = np.sin(2 * np.pi * df['mois'] / 12)
df['mois_cos'] = np.cos(2 * np.pi * df['mois'] / 12)
```

**Conséquence** : décembre et janvier ont des coordonnées (sin, cos) géométriquement proches dans le plan.

## 10.5. Détail famille 4 — Variables climatiques

| Variable | Calcul |
|---|---|
| `temp_moy_m`, `temp_min_m`, `temp_max_m` | Moyenne / min / max mensuel des températures horaires |
| `precip_cum_m` | Cumul mensuel des précipitations |
| `precip_cum_3m`, `precip_cum_6m`, `precip_cum_12m` | Cumul glissant |
| `humidite_moy` | Moyenne mensuelle |
| `vent_moy` | Vitesse moyenne |
| `rad_solaire_cum` | Cumul rayonnement solaire |
| `temp_anomalie_30y` | `(temp_moy_m − temp_normale_1991_2020) ` |
| `precip_anomalie_30y` | Idem pour précip |

**Calcul des anomalies** : pour chaque mois calendaire (M = 1 à 12), moyenne sur 1991-2020 → normale climatique. L'anomalie = écart à cette normale.

## 10.6. Détail famille 5 — Variables contextuelles SIG + piézométrie

| Variable | Source | Calcul |
|---|---|---|
| `ndvi` | Sentinel-2 | Moyenne mensuelle dans buffer 1 km |
| `ndwi` | Sentinel-2 | Idem |
| `pct_agricole` | CLC 2018 | Surface CLC 2.x dans buffer 1 km / surface buffer |
| `pct_urbain` | CLC 2018 | Idem CLC 1.x |
| `pct_foret` | CLC 2018 | Idem CLC 3.x |
| `pct_eau` | CLC 2018 | Idem CLC 5.x |
| `dist_step` | BD Carthage | Distance euclidienne STEP la plus proche (m) |
| `current_level` | ADES | Niveau piézométrique mensuel m NGF |
| `pente_moy` | MNT IGN RGE ALTI 5 m | Moyenne pente buffer 1 km |
| `rugosité` | MNT | Écart-type altitude buffer |
| `geol_dom` | BRGM | Classe géologique dominante (catégorielle) |

## 10.7. Détail famille 6 — Variables stationnelles

```python
df['station_id_encoded'] = pd.Categorical(df['code_station']).codes
df['type_cours_eau'] = df['code_station'].map(catalog_type)
df['lat_norm'] = (df['lat'] - df['lat'].min()) / (df['lat'].max() - df['lat'].min())
df['lon_norm'] = (df['lon'] - df['lon'].min()) / (df['lon'].max() - df['lon'].min())
```

**Effet** : les modèles globaux peuvent apprendre des **spécificités locales** sans avoir à entraîner un modèle par station.

## 10.8. Pourquoi pas de normalisation/standardisation ?

Les modèles à base d'arbres (LightGBM, XGBoost, RandomForest) sont **invariants aux transformations monotones** des features. Une normalisation aurait été utile pour des modèles linéaires ou des réseaux de neurones — pas dans notre cas. Économie de pré-traitement légitime.

---

# 11. MODÈLES ML — FONDEMENTS MATHÉMATIQUES

## 11.1. LightGBM (Microsoft, 2017)

### 11.1.1. Principe — Gradient boosting

Apprentissage **séquentiel** d'un ensemble d'arbres faibles :

```
F_0(x) = arg min_γ Σ L(y_i, γ)
F_m(x) = F_{m-1}(x) + ν · h_m(x)
```

où `h_m` est l'arbre à l'itération m, ajusté sur le **gradient négatif** de la perte L par rapport à `F_{m-1}` :

```
g_im = -∂L(y_i, F_{m-1}(x_i)) / ∂F_{m-1}(x_i)
```

`ν` est le **learning rate** (0,05 dans VisEauOise).

### 11.1.2. Spécificités LightGBM

**Croissance leaf-wise** : à chaque itération, on développe la feuille à plus grand gain. Plus expressif que level-wise, plus à risque de sur-apprentissage sur petits jeux.

**Histogrammes pré-calculés** : variables continues discrétisées en `max_bin` (255 par défaut) → recherche du split en O(bins) au lieu de O(N).

**GOSS — Gradient-based One-Side Sampling** : à chaque itération, on garde 100 % des exemples à fort gradient + un sous-échantillon aléatoire des exemples à faible gradient. Réduit le coût sans dégrader la performance.

**EFB — Exclusive Feature Bundling** : fusionne en une seule feature les features mutuellement exclusives (qui ne sont jamais non-nulles ensemble). Accélère le training sur données creuses.

### 11.1.3. Forces

- Vitesse extrême (quelques secondes pour 300 arbres × 30 000 lignes).
- Gestion native NaN.
- Variables catégorielles natives (Fisher 1958).
- Excellent sur tabulaire structuré.

### 11.1.4. Hyperparamètres VisEauOise

```python
params = {
  'objective': 'regression_l1',      # MAE
  'metric': 'mae',
  'n_estimators': 300,
  'learning_rate': 0.05,
  'num_leaves': 31,
  'min_data_in_leaf': 5,             # bas pour séries courtes
  'feature_fraction': 0.9,
  'bagging_fraction': 0.9,
  'bagging_freq': 5,
  'random_state': 42,
}
```

## 11.2. XGBoost (Chen & Guestrin, 2016)

### 11.2.1. Différences vs LightGBM

| Aspect | XGBoost | LightGBM |
|---|---|---|
| Croissance | level-wise | leaf-wise |
| Régularisation | L1 + L2 explicite | implicite |
| Ordre dérivée | Second (gradient + hessien) | Premier (gradient) |
| Catégorielles | one-hot par défaut | native |
| NaN | gestion native | gestion native |
| Vitesse | rapide | plus rapide |

### 11.2.2. Fonction de perte régularisée

```
Obj = Σ L(y_i, ŷ_i) + Σ Ω(f_k)
Ω(f) = γ T + (1/2) λ ||w||²
```

où `T` = nombre de feuilles, `w` = poids des feuilles, `γ`, `λ` = paramètres de régularisation.

### 11.2.3. Hyperparamètres VisEauOise

```python
params = {
  'objective': 'reg:absoluteerror',  # MAE
  'eval_metric': 'mae',
  'n_estimators': 300,
  'learning_rate': 0.05,
  'max_depth': 6,
  'subsample': 0.85,                 # bagging lignes
  'colsample_bytree': 0.85,          # bagging colonnes
  'tree_method': 'hist',             # rapide
  'early_stopping_rounds': 20,
  'random_state': 42,
}
```

## 11.3. RandomForest (Breiman, 2001)

### 11.3.1. Principe — Bagging

N arbres entraînés **indépendamment** sur des échantillons **bootstrap** du jeu (tirage avec remise, taille N).

À chaque split d'un arbre, sous-ensemble aléatoire de **`mtry` features** (par défaut `sqrt(p)` en classification, `p/3` en régression).

Prédiction finale = **moyenne** des prédictions des N arbres.

### 11.3.2. Effet statistique

Chaque arbre est un estimateur à **forte variance, faible biais**. La moyenne réduit la variance par un facteur ~1/N (si arbres indépendants), sans augmenter le biais. La double randomisation (bootstrap + sous-ensemble features) **décorrele** les arbres pour maximiser l'effet.

### 11.3.3. Forces

- **Stable sans tuning** : valeurs par défaut souvent optimales.
- **Robuste au bruit et aux outliers**.
- **Insensible aux transformations monotones**.
- **Out-of-bag estimate** : MSE sur les ~37 % des points non utilisés pour chaque arbre (validation gratuite).

### 11.3.4. Pourquoi RF est-il le grand gagnant (41 %) ?

**Robustesse sur séries courtes ou bruitées** — qui représentent une part importante de notre jeu. Le boosting tend à sur-apprendre les particularités du jeu d'entraînement quand les données sont rares ; le bagging moyenne plusieurs arbres indépendants → plus stable.

### 11.3.5. Hyperparamètres VisEauOise

```python
params = {
  'n_estimators': 300,
  'max_depth': None,                 # arbres complets
  'min_samples_split': 2,
  'min_samples_leaf': 1,
  'max_features': 'sqrt',            # mtry
  'random_state': 42,
  'n_jobs': -1,                      # parallélisé
}
```

### 11.3.6. Complexité algorithmique

`O(N · M · log(N) · √F)` où N = échantillons, M = arbres, F = features.

Pour VisEauOise : N ≈ 30 000, M = 300, F ≈ 50 → quelques secondes par modèle.

## 11.4. Prophet (Taylor & Letham, 2018 — Facebook)

### 11.4.1. Modèle additif décomposable

```
y(t) = g(t) + s(t) + h(t) + ε
```

- `g(t)` : tendance (linéaire ou logistique avec saturation).
- `s(t)` : saisonnalité par séries de Fourier.
- `h(t)` : effets d'événements ponctuels (jours fériés…).
- `ε` : bruit gaussien.

### 11.4.2. Tendance — points de changement

```
g(t) = (k + a(t)ᵀδ) · t + (m + a(t)ᵀγ)
```

où `a(t)` est un vecteur d'indicateurs de **changepoints** (points de changement de pente). Prophet détecte automatiquement les changements de régime.

### 11.4.3. Saisonnalité — séries de Fourier

```
s(t) = Σ_{n=1}^{N} [a_n cos(2πnt/P) + b_n sin(2πnt/P)]
```

où `P` est la période (annuelle = 365,25 ; hebdo = 7 ; etc.). N = ordre de Fourier.

### 11.4.4. Inférence bayésienne via Stan

Estimation par **MCMC** (Markov Chain Monte Carlo) ou **MAP** (Maximum A Posteriori). Fournit naturellement des **intervalles de confiance** par échantillonnage Monte Carlo.

### 11.4.5. Pourquoi Prophet ?

- Conçu **spécifiquement** pour séries temporelles à forte saisonnalité + données manquantes.
- Robuste sans tuning expert.
- Intervalles de confiance natifs.
- Tolérant aux changements de régime.

### 11.4.6. Limites

- **Modèle local** : un Prophet par série → coûteux en calcul (~2 s par série, dominant le pipeline ML).
- Légère **stochasticité** des intervalles (MCMC) — valeurs centrales déterministes.
- Pas adapté aux séries < 24 points.

## 11.5. SARIMA — Box-Jenkins, 1970

### 11.5.1. Notation

`SARIMA(p, d, q)(P, D, Q, s)`

- `p` : ordre AutoRegressif (nombre de valeurs passées).
- `d` : ordre d'Intégration (nombre de différenciations).
- `q` : ordre de Moyenne Mobile (nombre d'erreurs passées).
- `(P, D, Q, s)` : composantes saisonnières, `s = 12` pour mensuel.

### 11.5.2. Équation

```
Φ(B^s) φ(B) (1-B)^d (1-B^s)^D y_t = Θ(B^s) θ(B) ε_t
```

où `B` est l'opérateur de retard (`B y_t = y_{t-1}`).

### 11.5.3. Estimation

**Maximum de vraisemblance** sur la fonction de log-likelihood gaussienne. Implémentation : `statsmodels.tsa.statespace.SARIMAX`.

### 11.5.4. Configuration VisEauOise

```python
order = (1, 1, 1)
seasonal_order = (1, 1, 1, 12)
```

Ordre standard pour séries mensuelles. Retiré automatiquement si :

- Série < 24 points.
- L'estimation ne converge pas.

### 11.5.5. Pourquoi SARIMA — rôle assumé de garde-fou

SARIMA n'est jamais sélectionné comme meilleur dans VisEauOise (0/1 119). **Mais ce n'est pas un échec** : c'est le **benchmark de référence** historique en hydrologie. Tant qu'un modèle moderne le bat, on a la preuve empirique que ces modèles apportent une plus-value réelle. **Sans SARIMA dans la comparaison, l'argumentation scientifique serait fragilisée.**

---

# 12. HYPERPARAMÈTRES & JUSTIFICATIONS

## 12.1. Approche globale

**Hyperparamètres recommandés par la documentation officielle** de chaque librairie, ajustés après quelques essais manuels sur sous-ensemble représentatif. **Pas de grid search systématique ni d'optimisation bayésienne** : coût de calcul disproportionné pour gain marginal anticipé.

C'est une **limite méthodologique reconnue** : optimisation Optuna listée en perspective.

## 12.2. Justification du learning rate 0,05

- **0,1** : trop rapide, risque sur-apprentissage.
- **0,01** : trop lent, demande beaucoup plus d'arbres.
- **0,05** : valeur recommandée par les auteurs LightGBM/XGBoost pour tabulaire moyenne taille.

## 12.3. Justification de 300 arbres

- Avec early stopping (XGBoost) : converge généralement vers 100-200 arbres optimaux.
- 300 = plafond raisonnable en cas d'absence d'amélioration.
- Permet d'être sûr d'avoir le maximum de gain si le signal le permet.

## 12.4. Justification de min_data_in_leaf = 5

Bas, car nécessaire pour les **séries courtes** (certaines stations ont peu de données après filtrage). Standard à 20 sur jeux massifs ; 5 est ajusté à notre contexte.

## 12.5. Justification subsample/colsample 0,85

Bagging modéré réduit la variance sans tuer le signal. Standard sur tabulaire.

## 12.6. Justification global_margin = 0,97

Un modèle local (Prophet/SARIMA) n'est retenu que si sa MAE est ≤ 97 % de la meilleure MAE globale.

**Pourquoi 0,97 et pas 1,00 ?** Pour pénaliser le risque de sur-apprentissage des modèles locaux (entraînés sur peu de données par série). Une amélioration de 1-2 % n'est pas significative ; une amélioration ≥ 3 % l'est.

## 12.7. Justification min_points_serie = 8 / min_points_local = 18

- **8 points** : seuil minimum pour calculer un lag_12 (12 mois de recul) et avoir au moins quelques années.
- **18 points** : seuil pour activer Prophet/SARIMA, qui nécessitent plus de données pour identifier saisonnalité + tendance.

---

# 13. VALIDATION — BACKTEST WALK-FORWARD

## 13.1. Pourquoi pas de cross-validation classique ?

**Erreur méthodologique** : un random split utiliserait des points du **futur** pour prédire le **passé**, ce qui est **physiquement absurde** en condition opérationnelle réelle.

## 13.2. Principe walk-forward

Pour une série de N points :

```
Pli 1 : entraînement sur [0, 0.40·N]   → test sur [0.40·N, 0.50·N]
Pli 2 : entraînement sur [0, 0.50·N]   → test sur [0.50·N, 0.60·N]
Pli 3 : entraînement sur [0, 0.60·N]   → test sur [0.60·N, 0.70·N]
```

**Simulation rigoureuse** de ce qu'aurait donné le modèle s'il avait été déployé en production à chaque date intermédiaire.

## 13.3. Pourquoi 3 plis et pas 5 ou 10 ?

| Plis | Robustesse stat | Coût calcul |
|---|---|---|
| 3 | Suffisante | 1 119 × 5 × 3 = 16 785 entrainements ✅ |
| 5 | Meilleure | 1 119 × 5 × 5 = 27 975 ⚠️ |
| 10 | Excellente | 1 119 × 5 × 10 = 55 950 ❌ ingérable PC standard |

**Compromis retenu** : 3 plis donne une MAE moyenne suffisamment stable pour la sélection de modèle.

## 13.4. Métrique — MAE

**Mean Absolute Error** :

```
MAE = (1/n) · Σ |y_i - ŷ_i|
```

### Pourquoi MAE plutôt que RMSE ?

1. **Robustesse aux outliers** : un point aberrant ne pèse pas plus qu'un point normal. RMSE élève au carré → pénalité disproportionnée. Données Hub'Eau contiennent occasionnellement des erreurs de saisie → MAE plus prudente.
2. **Interprétabilité directe** : MAE = 3 sur les nitrates → "erreur moyenne de 3 mg/L". RMSE n'a pas cette propriété.

### Pourquoi pas R² ?

Le R² peut être élevé même quand le modèle se contente de reproduire la **tendance** sans capter la **dynamique**. Pour des séries temporelles, c'est trompeur. Le code expose néanmoins MAPE en métrique secondaire.

## 13.5. Garde-fous contre le data leakage

1. **Walk-forward** : aucune information du futur n'entre dans l'entraînement.
2. **Lags calculés sur série d'entraînement uniquement**, jamais sur l'ensemble.
3. **Normales météo 30 ans** : calculées sur la période complète (1991-2020) et **invariantes par série**, pas de leakage.
4. **Baseline naïve** (`lag_1` = prédiction) testée comme contrôle minimum.

---

# 14. SÉLECTION AUTOMATIQUE DU MEILLEUR MODÈLE

## 14.1. Règle de sélection

Pour chaque combinaison station × paramètre :

```python
best_global = min(MAE_LightGBM, MAE_XGBoost, MAE_RF)
best_local  = min(MAE_Prophet, MAE_SARIMA)

if best_local <= 0.97 * best_global:
    selected = local_winner
else:
    selected = global_winner
```

**Logique** : un modèle local n'est retenu que s'il bat les modèles globaux d'au moins 3 %. Sinon, on privilégie le global plus robuste.

## 14.2. Sortie JSON par série

```json
{
  "station_id": "03132870",
  "parametre": "Nitrates",
  "best_model": "Prophet",
  "best_mae": 2.34,
  "confiance": "haute",
  "moyenne_observee": 24.5,
  "mae_relative_pct": 9.5,
  "all_models": {
    "LightGBM":     {"mae": 3.12},
    "XGBoost":      {"mae": 3.05},
    "RandomForest": {"mae": 2.87},
    "Prophet":      {"mae": 2.34, "lower": [...], "upper": [...]},
    "SARIMA":       {"mae": 4.21}
  },
  "historique": [
    {"date": "2006-01", "valeur": 18.2}, ...
  ],
  "predictions_6m": [
    {"date": "2026-05", "valeur": 23.1, "lower": 21.2, "upper": 25.0}, ...
  ],
  "predictions_12m": [...]
}
```

## 14.3. Distribution finale des meilleurs modèles

| Modèle | Type | Cas gagnés | Part |
|---|---|---|---|
| RandomForest | global | **462** | **41 %** |
| Prophet | local | **312** | **28 %** |
| XGBoost | global | **182** | **16 %** |
| LightGBM | global | **163** | **15 %** |
| SARIMA | local | **0** | **0 %** |
| **Total** | | **1 119** | **100 %** |

## 14.4. Indicateur de confiance

Trois classes définies par la métrique normalisée **MAE / ȳ** :

| Classe | Critère | Cas | Part |
|---|---|---|---|
| **Haute** | MAE/ȳ < 10 % | 388 | 35 % |
| **Moyenne** | 10 % ≤ MAE/ȳ < 25 % | 271 | 24 % |
| **Faible** | MAE/ȳ ≥ 25 % | 460 | 41 % |

---

# 15. RÉSULTATS DÉTAILLÉS PAR PARAMÈTRE

## 15.1. Confiance haute par paramètre — extraits

| Paramètre | Stations | Confiance haute | % |
|---|---|---|---|
| pH | 56 | 56 | 100 % |
| Oxygène dissous | 54 | 46 | 85 % |
| Conductivité | — | — | 76 % |
| Nitrates | 53 | 25 | 47 % |
| Plomb | 22 | 12 | 55 % |
| Glyphosate | — | — | 31 % |
| Cuivre | 24 | 3 | 12 % |
| AMPA | — | — | 21 % |
| Atrazine | — | — | 15 % |
| Orthophosphates | 53 | 7 | 13 % |
| DBO5 | — | — | 13 % |

## 15.2. Lecture interprétative par famille

### Nutriments

- **Nitrates** : 47 % en confiance haute. Saisonnalité marquée (lessivage hivernal), tendance baissière à confirmer. RandomForest et Prophet se partagent les sélections.
- **Orthophosphates** : 13 % en confiance haute. Dynamique erratique, événements ponctuels difficiles à anticiper.

### Physico-chimie générale

- **pH** : 100 %. Très stable inter-annuellement. Information dans `lag_1`.
- **Oxygène dissous** : 85 %. Saisonnalité thermique inversée (minimum estival).
- **Conductivité** : 76 %. Stable sur cours d'eau crayeux.

### Métaux lourds

- Beaucoup sous seuil de détection sauf ponctuellement (cuivre près des rejets urbains, zinc en aval industriel).
- Plomb 55 %, zinc 57 %, cuivre 12 %.
- Faible couverture (24 à 2 stations selon métal) → portée statistique limitée.

### Pesticides

- Famille la plus difficile : 70 % des valeurs sous seuil de détection sur certaines molécules.
- Confiance haute : 15-20 % seulement.
- AMPA et métolachlore les meilleurs (saisonnalité campagnes printanières).

## 15.3. Patrons spatiaux

- **Concentrations nitrates les plus élevées** : amont du Thérain et affluents sud (zones agricoles intensives).
- **Ammonium et phosphore élevés** : aval Beauvais (influence STEP).

## 15.4. Tendances temporelles 2006-2026

Caractérisation par tests **Mann-Kendall** + **estimateur de Sen** prévue en perspective S9 (publication). Non intégrée au pipeline v6.0 actuel.

## 15.5. Importance des variables explicatives — top 5

1. **`lag_1`** ~95 % — persistance temporelle.
2. **`current_level`** ~82 % — recharge aquifère.
3. **`roll_12`** ~70 % — tendance saisonnière.
4. **Mois cyclique** ~50 % — effet calendaire.
5. **`precip_cum_3m`** ~40 % — forçage hydrologique court.

Variables SIG (NDVI, % agricole) < 20 % en moyenne mais significatives sur pesticides + phosphore.

---

# 16. DASHBOARD INTERACTIF

## 16.1. Architecture choisie

**HTML, CSS, JavaScript pur** — pas de framework lourd (React, Vue, Angular). Données chargées depuis un **fichier JSON statique** de 9,6 Mo (`predictions.json`).

**Avantages** :

- Hébergeable sur n'importe quel serveur statique (Apache, Nginx, GitHub Pages, Netlify).
- Pas de serveur Python à maintenir.
- Charge rapide.
- Léger.
- Auditable par n'importe quel développeur web.

## 16.2. Quatre pages

| Page | Public cible | Contenu |
|---|---|---|
| `index.html` | Tout public | Vue d'ensemble + chiffres-clés |
| `public.html` | Grand public, élus | Carte interactive Leaflet, code couleur DCE, fiches station |
| `analyse.html` | Scientifiques | Historique + prédiction multi-modèles + intervalles de confiance |
| `methodologie.html` | Curieux | Page pédagogique sur la démarche |

## 16.3. Stack technique

| Composant | Bibliothèque | Version |
|---|---|---|
| Cartographie | Leaflet | 1.9.x |
| Tuiles cartes | OpenStreetMap | — |
| Graphiques | Chart.js | 4.x |
| Données | JSON statique | — |
| Style | CSS pur + variables CSS | — |

## 16.4. Fonctionnalités

- Affichage prédiction centrale + bornes basse/haute (Prophet seulement, autres modèles point).
- Code couleur DCE 5 classes appliqué aux mesures et aux prédictions.
- Filtres par station, paramètre, horizon (court 6 mois / long 12 mois).
- Export CSV des séries et prédictions.
- Comparaison visuelle des 5 modèles en surimpression.
- Zoom temporel sur la chronique.

## 16.5. Pourquoi pas Streamlit ou Dash ?

- **Streamlit** : aurait nécessité un serveur Python persistant, contraire à l'objectif d'autonomie.
- **Dash** : idem.
- **Architecture statique** : choix délibéré pour minimiser la barrière d'entrée et garantir l'archivage long terme.

---

# 17. REPRODUCTIBILITÉ

## 17.1. Quatre mécanismes

1. **Random seeds fixes (42)** dans tous les modèles ML.
2. **Versions des dépendances épinglées** dans `pyproject.toml` (versions minimales par minor).
3. **Données brutes archivées** dans `data/raw/` (CSV horodatés).
4. **Pipeline idempotent** : on peut le relancer intégralement avec une seule commande.

## 17.2. Procédure de reproduction complète

```bash
git clone <repo>
cd VisEauOise
pip install -e ".[ml,dev]"

# Pipeline complet — environ 2 à 3 h
viseauoise-stations
viseauoise-analyses
viseauoise-meteo
viseauoise-master
viseauoise-master-fix
viseauoise-master-sig
viseauoise-compress
viseauoise-predict

# Tests
pytest -v
```

## 17.3. Déterminisme

- **Valeurs centrales des prédictions** : déterministes (même résultat à chaque run).
- **Intervalles de confiance Prophet** : légèrement stochastiques (sampler MCMC). Mais valeurs centrales identiques.

## 17.4. Temps d'exécution détaillé

| Étape | Durée | % du total |
|---|---|---|
| Acquisition Hub'Eau | ~30 min | 18 % |
| Acquisition météo | ~10 min | 6 % |
| Master + corrections + SIG | ~5 min | 3 % |
| Compression | ~2 min | 1 % |
| **ML pipeline** | **~2 h** | **72 %** |
| **Total** | **~2 h 47** | 100 % |

ML dominé par Prophet (entraînement local Stan + MCMC) + SARIMA.

---

# 18. LIMITES & BIAIS

## 18.1. Limites assumées (5)

### L1 — Absence des débits hydrologiques

Les débits instantanés et moyennes mensuelles influencent **directement** la dilution des polluants. Disponibles via API Hub'Eau Hydrométrie. **Principale voie d'amélioration identifiée.**

### L2 — Pas de prise en compte des événements ponctuels

Modèles statistiques prédisent une **dynamique moyenne** conditionnée sur les forçages. Ne peuvent par construction anticiper :

- Rejet accidentel (industriel, STEP).
- Crue exceptionnelle.
- Événement climatique extrême ponctuel.

### L3 — Absence de modèle d'ensemble

Un **stacking** des 5 modèles pondéré par MAE améliorerait probablement la performance moyenne de quelques pourcents (SAGI et ROKACH, 2018). Au prix d'une complexité accrue et d'une moindre interprétabilité.

### L4 — Pas de validation externe par expert

Aucune confrontation à l'expertise métier d'hydrologues d'Agences de l'eau dans le cadre temporel du MIR.

### L5 — 41 % de séries en confiance faible

Chiffre élevé, **assumé**, traduisant les limites intrinsèques :

- Séries trop courtes (< 24 points).
- Paramètres souvent sous seuil de détection (pesticides).
- Variabilité analytique inter-laboratoires.

## 18.2. Biais identifiés (3)

### Biais de sélection

32 paramètres choisis parmi des centaines disponibles, en privilégiant les mieux suivis. Polluants émergents (PFAS, microplastiques, résidus médicamenteux) sous-représentés.

### Biais géographique

143 stations ne couvrent pas uniformément le territoire. Sur-représentation des zones agricoles monitorées, sous-représentation des zones forestières / amont.

### Biais temporel

La qualité du monitoring s'est améliorée avec le temps (densification réseau, certification labos). Donne artificiellement plus de poids aux dernières années dans l'apprentissage statistique.

## 18.3. Sources d'incertitude

1. **Acquisition** : hétérogénéité labos, fréquences variables, gestion sous-seuil.
2. **Modélisation** : choix hyperparamètres, marge tolérance arbitraire 0,97, convergence SARIMA instable.
3. **Structurelles** : 3 biais ci-dessus.

L'indicateur de confiance à 3 niveaux objective une part de ces incertitudes et les communique aux utilisateurs.

---

# 19. PERSPECTIVES PRIORISÉES

## 19.1. Court terme (6-12 mois)

| Priorité | Action | Effort |
|---|---|---|
| **1** | Intégration débits Hub'Eau Hydrométrie | Élevé |
| **2** | Modèle d'ensemble pondéré MAE | Moyen |
| **3** | Optimisation hyperparamètres Optuna | Moyen |
| 4 | Variables Écophyto (campagnes, surfaces traitées) | Élevé |
| 5 | Tests Mann-Kendall systématiques | Faible |
| 6 | Validation externe par expert métier | Variable |

## 19.2. Moyen terme (1-3 ans)

- **Extension à d'autres bassins** : Aisne, Somme — validation généralisation méthodologique.
- **Refresh mensuel automatisé** : passage du prototype recherche à outil opérationnel.
- **Système d'alertes** sur dépassement de seuil par email/webhook.
- **API REST publique** d'interrogation des prédictions par tiers.

## 19.3. Long terme (3+ ans)

- **Couplage modèle physique** type SWAT (ARNOLD et al., 1998) ou MODFLOW/GIBSI (ROUSSEAU et al., 2000) → contraintes physiques sur prédictions long horizon (>12 mois).
- **Architecture Transformer** (LIM et al., 2021) avec jeu de données plus grand.
- **Couplage avec capteurs IoT** en temps réel pour calibration continue.
- **Modèle bayésien hiérarchique** explicite station > paramètre.

---

# 20. Q&R APPROFONDI — QUESTIONS TECHNIQUES

## 20.1. Pourquoi Python plutôt que R ou Julia ?

Trois raisons :

1. **Écosystème ML mature** : scikit-learn, LightGBM, XGBoost, Prophet, statsmodels — meilleure couverture algorithmique.
2. **Bibliothèques web** : requests, pandas — collecte API très facile.
3. **Adoption industrielle** : Python est le standard data science. Garantit la maintenabilité par n'importe quelle équipe.

R aurait été pertinent pour la dimension statistique pure, Julia pour la performance — mais l'écart en Python est marginal et l'écosystème ML/web supérieur.

## 20.2. Pourquoi pas Docker ou un container ?

**Choix délibéré** : `pip install -e .` est plus léger et s'intègre directement à un environnement académique. Docker ajouterait une couche d'abstraction non nécessaire pour un projet de recherche reproductible.

C'est une perspective si on industrialise (refresh mensuel automatisé, déploiement cloud).

## 20.3. Le pipeline est-il parallélisable ?

**Partiellement** :

- **Acquisition Hub'Eau** : limitée par le throttling API → parallélisation peu utile.
- **Acquisition météo** : déjà mutualisée par cellule → quasi-optimal.
- **ML modèles globaux** : RandomForest natif `n_jobs=-1`. LightGBM/XGBoost configurables.
- **ML modèles locaux** : Prophet/SARIMA — parallélisable par série via `joblib.Parallel` (perspective).

## 20.4. Comment garantir l'absence de data leakage ?

Quatre garde-fous :

1. **Walk-forward respecte l'ordre temporel** strictement.
2. **Lags calculés sur série d'entraînement uniquement** (à chaque pli).
3. **Normales météo 30 ans** : invariantes par série, calcul global légal.
4. **Test baseline `lag_1`** : si on ne bat pas la naïve, alarme rouge.

## 20.5. Pourquoi pas de tuning bayésien (Optuna) ?

**Coût de calcul** : Optuna sur 5 modèles × 1 119 séries × 100 essais = 559 500 entraînements supplémentaires. Hors scope MIR.

**Gain anticipé marginal** : la littérature montre que les hyperparamètres recommandés sont déjà proches de l'optimum sur tabulaire moyenne taille.

**Perspective explicite** : priorité 3 court terme.

## 20.6. Comment gérez-vous les pannes API ?

- **Retry exponentiel** : 3 tentatives avec backoff (`request_sleep_s: 1.2`, doublé à chaque échec).
- **Logging code HTTP** : `acquisition.log`.
- **Resumable** : `progression_*.csv` permet de reprendre exactement où on a été interrompu.
- **Pas de fallback automatique** : on s'arrête plutôt que de polluer le jeu avec des données partielles.

## 20.7. Pourquoi un encodage cyclique sin/cos pour le mois ?

Sans cela, l'algorithme considère décembre (12) éloigné de janvier (1). Avec :

```
mois_sin(12) = sin(2π) ≈ 0
mois_cos(12) = cos(2π) = 1
mois_sin(1)  = sin(π/6) ≈ 0.5
mois_cos(1)  = cos(π/6) ≈ 0.87
```

Distance euclidienne (12, 1) en encodage cyclique ≈ 0,52 ; en encodage numérique brut = 11. Le cyclique est **30× plus correct** pour exprimer la proximité réelle.

## 20.8. Quels tests avez-vous écrits ?

`tests/test_config.py` :

- Charge `config.yaml` sans erreur.
- Sections `paths`, `api`, `zone`, `temporal`, `ml`, `parametres`, `seuils` présentes.
- 32 paramètres exactement.

`tests/test_predictions_schema.py` :

- Format JSON valide.
- Clés obligatoires : `station_id`, `parametre`, `best_model`, `best_mae`, `confiance`, `historique`, `predictions_6m`, `predictions_12m`.
- Valeurs cohérentes (best_mae > 0, confiance ∈ {haute, moyenne, faible}).

`tests/test_qualite.py` :

- Scoring DCE 5 classes correct sur cas connus.
- Mode `inv: true` (oxygène) inverse correctement.
- Mode `inv: ph` bivalent correct.

## 20.9. Comment auditeriez-vous un nouveau bassin avec votre pipeline ?

**Procédure standard** :

1. Modifier `config.yaml` :
   - `zone.latitude`, `zone.longitude`, `zone.rayon_km` → cible.
   - `zone.departements` → liste cibles.
2. Lancer `viseauoise-stations` puis `viseauoise-analyses`.
3. Vérifier que > 50 stations sont retenues (sinon couverture insuffisante).
4. Lancer le reste du pipeline.
5. Examiner la distribution des modèles : si SARIMA gagne, c'est un signal d'alerte (séries trop courtes, ML moderne sous-performant).

Le code est conçu pour qu'aucune modification ne soit nécessaire en dehors du YAML.

## 20.10. Quelle est la limite haute de votre pipeline en termes de stations ?

**Goulots d'étranglement** :

- **Acquisition Hub'Eau** : ~5 000 stations × 32 paramètres × 20 ans → impossible en moins de 24h sans parallélisation.
- **ML local** : Prophet ~2 s par série → 50 000 stations × 32 = 1,6M séries × 2s ≈ 900h. Inenvisageable sans cluster.

**Sweet spot actuel** : 100-300 stations sur un bassin cohérent.

**Pour scale national** : il faudrait Spark/Dask + cluster cloud.

---

# 21. Q&R APPROFONDI — QUESTIONS SCIENTIFIQUES

## 21.1. Pourquoi 50 mg/L pour les nitrates ?

**Norme Directive Nitrates 91/676/CEE** établie sur la base d'études toxicologiques OMS des années 1970 (méthémoglobinémie nourrisson). **Valeur de référence**, pas un seuil de toxicité aigüe — il sert de plafond précautionneux.

L'OMS confirme cette valeur dans ses guidelines successives (1993, 2011, 2022).

## 21.2. Quelle est la différence physico-chimique entre NO₃⁻ et N-NO₃ ?

- **NO₃⁻** : masse moléculaire 62 g/mol (N + 3O = 14 + 48).
- **N-NO₃** : masse de l'azote dans le nitrate = 14 g/mol.

**Conversion** : 1 mg(N-NO₃)/L = 4,427 mg(NO₃)/L (ratio 62/14).

Les deux conventions coexistent dans Hub'Eau selon la chaîne d'analyse. **Notre pipeline normalise tout en mg(NO₃)/L** dans `04b_corriger_master.py`.

## 21.3. Pourquoi l'AMPA est-il plus persistant que le glyphosate ?

L'AMPA (acide aminométhylphosphonique) résulte de la dégradation microbienne du glyphosate par rupture de la liaison C-N. C'est un **produit final métabolique** :

- Plus polaire que le glyphosate → moins biodégradable.
- Demi-vie environnementale : ~30-90 jours pour glyphosate, **>100 jours** pour AMPA selon conditions.
- Adsorption forte sur particules → relargage progressif.

Conséquence : AMPA est **plus fréquemment détecté** dans les eaux que sa molécule mère.

## 21.4. La craie sénonienne, c'est quoi exactement ?

- **Sénonien** : étage géologique du Crétacé supérieur, regroupant Coniacien + Santonien + Campanien + Maastrichtien (89-66 Ma).
- **Craie** : roche sédimentaire fine, blanche, composée à >95 % de carbonate de calcium (CaCO₃) sous forme de coccolithes (squelettes de microalgues).
- **Porosité matricielle** : 20-40 % (élevée, eau stockée dans les pores).
- **Perméabilité matricielle** : faible (eau bouge mal dans la roche).
- **Perméabilité de fissures** : élevée (eau bouge vite dans les diaclases).

**Cocktail singulier** : grande capacité de stockage + grande capacité de transmission → aquifère majeur du Bassin parisien.

## 21.5. Pourquoi la température de l'eau influence-t-elle l'O₂ dissous ?

Loi de Henry : la solubilité d'un gaz dans un liquide est proportionnelle à sa pression partielle ET inversement liée à la température.

```
[O₂]_sat ≈ 14,6 mg/L à 0 °C
[O₂]_sat ≈  9,1 mg/L à 20 °C
[O₂]_sat ≈  7,5 mg/L à 30 °C
```

→ Cours d'eau réchauffé en été = O₂ moins soluble + métabolisme microbien plus rapide consommant l'O₂ → **double stress estival**.

## 21.6. Peut-on traiter cette problématique sans ML, juste statistiquement ?

**Oui, partiellement** :

- **Mann-Kendall** détecte les tendances long terme.
- **Décomposition STL / SARIMA** modélise saisonnalité + tendance.
- **Régression linéaire multivariée** sur features bien choisies.

**Limites des approches classiques** :

- Hypothèses paramétriques fortes (linéarité, gaussianité, stationnarité après différenciation).
- Ne capturent pas les **interactions complexes** entre features (ex : effet conjoint pluie + niveau nappe + saison).
- Performance médiocre sur séries courtes hétérogènes.

C'est pourquoi VisEauOise garde **SARIMA comme garde-fou** mais privilégie le ML pour la sélection finale.

## 21.7. Pouvez-vous expliquer pourquoi RandomForest reduit la variance ?

Soit `B` arbres entraînés sur des bootstraps. La prédiction RF :

```
ŷ_RF(x) = (1/B) Σ ŷ_b(x)
```

La variance d'une moyenne d'estimateurs identiquement distribués mais corrélés `ρ` :

```
Var(ŷ_RF) = ρ σ² + ((1-ρ)/B) σ²
```

Si `ρ → 0` (arbres décorrélés grâce à `mtry < p`), `Var(ŷ_RF) → σ²/B`, soit une réduction par facteur B.

Si `ρ = 1` (arbres identiques), pas de réduction. **D'où l'importance de la randomisation des features**.

## 21.8. La normale climatique 1991-2020 est-elle pertinente sur la zone ?

- Période fixée par l'OMM comme **standard pour la période de référence climatique**.
- Couverture spatiale Open-Meteo (réanalyse ERA5) : excellente sur l'Europe.
- Représentativité Beauvaisis : oui, climat océanique tempéré stable sur cette période.
- **Limite** : 1991-2020 inclut déjà le réchauffement, donc l'anomalie est conservatrice par rapport à 1961-1990. C'est délibéré (référence WMO actualisée).

## 21.9. Vos prédictions sont-elles compatibles avec les modèles physiques ?

**Approche complémentaire**, pas substitutive :

- **Modèle physique** (SWAT, MODFLOW, GIBSI) : représente explicitement les processus hydrologiques + transferts. Forte demande en données + calibration. Bon long terme.
- **Modèle statistique** (VisEauOise) : laisse les données révéler les régularités. Faible demande en pré-connaissance. Bon court-moyen terme.

**Couplage envisagé** : utiliser le ML pour la prédiction court terme (6 mois) où la statistique excelle, et le physique pour le long terme (>12 mois) où la conservation de la masse devient critique.

## 21.10. La pente de Sen, c'est quoi ?

Estimateur **non paramétrique** de tendance proposé par Sen (1968) :

```
β̂ = mediane{ (y_j - y_i) / (j - i) | i < j }
```

= **médiane des pentes** entre toutes les paires de points.

**Avantages vs régression linéaire** :

- Robuste aux outliers (médiane, pas moyenne).
- Pas d'hypothèse de normalité résidus.
- Résiste à un % significatif de points aberrants.

**Couplage** : Mann-Kendall pour test significativité (test de tendance), Sen pour quantifier la pente.

---

# 22. Q&R APPROFONDI — QUESTIONS CRITIQUES & PIÈGES

## 22.1. « C'est de l'ingénierie, pas de la recherche »

**Réponse honnête** : il y a les deux dimensions, et c'est une force du MIR.

- **Dimension ingénierie** : pipeline industriel, package installable, dashboard.
- **Dimension recherche** : comparaison rigoureuse de 5 modèles sur 1 119 séries, validation walk-forward, indicateur de confiance, contribution empirique.

La frontière entre science et ingénierie est de plus en plus poreuse en sciences des données — c'est précisément ce qui caractérise un **Mémoire d'Initiation à la Recherche** moderne.

## 22.2. « Vous prédisez sans expliquer la physique »

Je **modélise la manifestation observable**, je ne prétends pas **expliquer** la physique sous-jacente. Approche **data-driven** assumée. Un modèle physique n'est pas substituable, il est **complémentaire**.

Perspective explicite : couplage avec SWAT/MODFLOW listée.

## 22.3. « 41 % de confiance faible, c'est un échec »

Non, c'est une caractéristique **assumée et explicitée**.

- Sur les 460 séries en confiance faible, ~70 % ont moins de 24 points historiques → la statistique ne peut pas faire mieux.
- ~20 % concernent des pesticides souvent sous seuil de détection → information physique manquante.
- ~10 % ont une variabilité intrinsèque élevée (ex : MES ponctuels post-orage).

**Pour ces 41 %, masquer l'incertitude serait malhonnête**. La force du projet est de **catégoriser** et **transmettre** explicitement la confiance.

## 22.4. « Comment évitez-vous que vos prédictions servent de base à de mauvaises décisions politiques ? »

Trois principes :

1. **Confiance explicite** systématique → l'utilisateur sait ce qu'il regarde.
2. **Code couleur DCE** + intervalles de confiance affichés → pas de chiffre nu.
3. **Documentation pédagogique** sur `methodologie.html` → le lecteur peut comprendre les hypothèses.

Mais au final : **la responsabilité de la décision incombe à l'utilisateur**, pas au modèle. VisEauOise est un outil d'aide, pas un oracle.

## 22.5. « Si je vous donne une nouvelle station demain, votre modèle fonctionnera ? »

**Distinction** :

- **Modèles globaux** (LightGBM, XGBoost, RF) : oui, ils peuvent prédire pour une station jamais vue, à condition que les variables stationnelles soient renseignées (lat, lon, contexte SIG).
- **Modèles locaux** (Prophet, SARIMA) : non, ils requièrent un historique minimum (≥ 18 points → environ 1,5 an de données mensuelles).

**Conséquence** : pour une nouvelle station, on commence par les modèles globaux ; on bascule sur les locaux quand on a accumulé assez d'historique.

## 22.6. « Avez-vous fait valider par un hydrologue ? »

*[Question piège — répondre honnêtement.]*

**Pas formellement** dans le cadre temporel du MIR. C'est une **limite assumée (L4)**. La validation par expert métier — hydrologue d'agence de l'eau, chercheur BRGM — est listée explicitement comme **étape essentielle** avant tout usage opérationnel.

## 22.7. « Vos résultats sont-ils généralisables hors Beauvaisis ? »

**En l'état, non** : modèles entraînés sur les caractéristiques spécifiques (craie sénonienne, agriculture céréalière intensive, climat océanique tempéré).

**La méthodologie, en revanche, oui** : il suffit de modifier `config.yaml` pour la zone cible. C'est l'un des objectifs explicites du projet — fournir un **template reproductible**.

## 22.8. « Ne tombez-vous pas dans le solutionnisme technologique ? »

Risque réel, à discuter ouvertement.

- **Le ML ne remplace pas la régulation** : la DCE reste l'outil structurant.
- **Le ML ne remplace pas le terrain** : les capteurs et prélèvements restent indispensables.
- **Le ML ne remplace pas l'expertise** : un hydrologue sait identifier des phénomènes que l'algorithme ne capture pas.

**Notre positionnement** : un outil **complémentaire** au monitoring institutionnel, pas un substitut.

## 22.9. « Vos modèles peuvent-ils être audités ? »

**Oui, complètement** :

- **Code source open** sur GitHub.
- **Hyperparamètres** dans `config.yaml`.
- **Random seeds** fixes.
- **Données brutes** archivées dans `data/raw/`.
- **Logs** détaillés (`acquisition.log`, `predictions.log`).
- **Tests unitaires** (`pytest`).
- **Importance des features** exposée dans le dashboard.

→ Tout chercheur peut reproduire, auditer, contester nos résultats.

## 22.10. « Comment réagissez-vous si je vous dis que votre méthode est triviale ? »

**Reconnaître le compliment** : oui, chaque brique technique est connue de l'état de l'art (gradient boosting, walk-forward, Prophet, RF). **Il n'y a aucune innovation algorithmique**.

**La contribution** est dans :

1. **L'intégration multi-sources** (4 fournisseurs publics rarement combinés à cette échelle).
2. **L'application empirique** (1 119 séries réelles validées par walk-forward).
3. **La restitution opérationnelle** (dashboard public + code open).
4. **L'industrialisation** (pipeline reproductible + package pip-installable).

C'est une contribution **d'ingénierie de la recherche**, dans la lignée des MIR scientifiques modernes.

## 22.11. « Quel est votre résultat le plus défendable ? »

**35 % des 1 119 séries en confiance haute** sur prédictions à 6 mois. C'est-à-dire : **pour près de 400 combinaisons station-paramètre**, notre outil donne une prédiction dont l'erreur est inférieure à 10 % de la valeur moyenne.

Sur un domaine où la prédiction publique reproductible était **inexistante** auparavant, c'est **un résultat opérationnellement utile**.

## 22.12. « Si on devait critiquer un seul choix méthodologique, lequel ? »

Honnêtement : la **marge de tolérance global_margin = 0,97** appliquée aux modèles locaux. Ce 3 % est **arbitraire** et n'a pas été justifié par une étude empirique poussée. Si on relaxait à 1,00, Prophet remporterait probablement quelques dizaines de cas supplémentaires.

C'est un compromis pragmatique pour pénaliser le risque de sur-apprentissage local — mais on aurait pu calibrer ce paramètre par cross-validation imbriquée. Perspective d'amélioration légitime.

## 22.13. « Peut-on prouver que votre pipeline est correct ? »

**Pas formellement** (les pipelines ML ne sont pas vérifiables au sens mathématique strict). **Mais on peut le valider empiriquement** :

- Tests unitaires sur composants critiques.
- Comparaison avec baseline naïve (`lag_1` = prédiction).
- Cohérence avec littérature comparable (Bekti et al. 2025 : MAE relatives 15-35 %).
- Reproductibilité bit-à-bit des valeurs centrales.
- Audit par tiers possible (open-source).

**Sans aller plus loin que ce que la littérature permet**, ces 5 garde-fous fournissent un niveau de confiance acceptable pour un MIR.

---

# 23. BIBLIOGRAPHIE CLÉS

## 23.1. Cadre réglementaire

- PARLEMENT EUROPÉEN, 2000. *Directive 2000/60/CE*. JOCE L 327.
- COMMISSION EUROPÉENNE, 2021. *Rapport mise en œuvre DCE*. COM(2021) 970.
- AGENCES DE L'EAU, 2003. *SEQ-Eau version 2*. Paris.
- AGENCE DE L'EAU SEINE-NORMANDIE, 2022. *SDAGE 2022-2027*. Nanterre.

## 23.2. Géologie & hydrogéologie

- BRGM, 2015. *Référentiel hydrogéologique BDLISA*.
- BAULT, V., FOLLET, R., 2007. *Atlas Hydrogéologique de l'Oise*. BRGM/RP-59757-FR.
- COMBE, M., 2011. *Atlas hydrogéologique de l'Oise*. BRGM/RP-59757-FR.
- DUMAS, E., 2014. *Hydrogéologie de la craie du Bassin parisien*. Thèse, Mines ParisTech.
- DE WEVER, A., 2002. *Karstification et vulnérabilité des aquifères carbonatés*. Thèse, UPMC.

## 23.3. Pollutions & qualité des eaux

- LE GALL et al., 2013. *Variabilité spatio-temporelle des nitrates*. Revue Sciences de l'Eau.
- LOOS et al., 2009. *EU-wide survey of polar organic persistent pollutants*. Env. Pollution.
- DELPLA et al., 2009. *Impacts of climate change on surface water quality*. Env. International.
- CHAPMAN, D. (éd.), 1996. *Water Quality Assessments*. Chapman & Hall / WHO.

## 23.4. Statistique classique

- BOX, JENKINS, 1970. *Time Series Analysis: Forecasting and Control*.
- HIPEL, McLEOD, 1994. *Time Series Modelling of Water Resources*.
- MANN, 1945. *Nonparametric tests against trend*. Econometrica.
- KENDALL, 1975. *Rank Correlation Methods*.
- SEN, 1968. *Estimates of regression coefficients based on Kendall's tau*.

## 23.5. Machine Learning

- BREIMAN, 2001. *Random Forests*. Machine Learning.
- FRIEDMAN, 2001. *Greedy function approximation: A gradient boosting machine*. Annals of Stat.
- CHEN, GUESTRIN, 2016. *XGBoost: A Scalable Tree Boosting System*. KDD.
- KE et al., 2017. *LightGBM: A Highly Efficient Gradient Boosting Decision Tree*. NeurIPS.
- TAYLOR, LETHAM, 2018. *Forecasting at scale*. American Statistician (Prophet).
- WOLPERT, 1996. *The lack of a priori distinctions between learning algorithms* (No Free Lunch).
- GRINSZTAJN et al., 2022. *Why do tree-based models still outperform deep learning on typical tabular data?* NeurIPS.
- HOCHREITER, SCHMIDHUBER, 1997. *Long Short-Term Memory*.
- LIM et al., 2021. *Temporal Fusion Transformers*. Int. J. Forecasting.
- VASWANI et al., 2017. *Attention Is All You Need*. NeurIPS.
- SAGI, ROKACH, 2018. *Ensemble learning: A survey*. WIREs Data Mining.

## 23.6. Applications eaux & ML

- TYRALIS et al., 2019. *A brief review of random forests for water resources applications*. Water.
- BEKTI et al., 2025. *Machine learning and topological kriging for river water quality data*. AIMS Env. Sci.
- ZHU et al., 2022. *Comparison of ML methods for water quality prediction*.
- ASCOTT et al., 2024. *Regional scale evaluation of nitrate fluctuations*. J. Hydrology.
- KRATZERT et al., 2018. *Rainfall-runoff modelling using LSTM*. HESS.
- SOLOMATINE, OSTFELD, 2008. *Data-driven modelling: Some past experiences and new approaches*. JHI.

## 23.7. Modèles physiques

- ARNOLD et al., 1998. *Large area hydrologic modeling — SWAT*. JAWRA.
- NEITSCH et al., 2002. *SWAT theoretical documentation*.
- ROUSSEAU et al., 2000. *GIBSI: An integrated modelling system*. J. Hydrology.

## 23.8. Données et infrastructure

- COPERNICUS, 2018. *Corine Land Cover 2018 — User Manual*.
- ESA, 2015. *Sentinel-2 User Handbook*.
- IGN, 2020. *BD Carthage*.
- OFB, 2023. *Hub'Eau API documentation*.
- OPEN-METEO, 2023. *Open-Meteo API documentation*.

---

# 24. GLOSSAIRE ÉTENDU

## 24.1. Géologie / hydrogéologie

- **Aquifère** : formation géologique perméable contenant et permettant la circulation d'une nappe.
- **Aquifère de la craie** : nappe principale du Bassin parisien dans la craie sénonienne.
- **Diaclase** : fissure géologique sans déplacement.
- **Eutrophisation** : enrichissement excessif en nutriments → prolifération algale → déficit O₂.
- **Étiage** : période de niveau le plus bas d'un cours d'eau.
- **Karst** : roche carbonatée à dissolution intense, réseaux de fissures ouvertes.
- **Lessivage** : entraînement de polluants solubles dans l'eau d'infiltration.
- **Masse d'eau** : unité de gestion DCE (cours d'eau, plan d'eau, nappe, eau côtière).
- **Mètres NGF** : Nivellement Général de la France — altitude par rapport au niveau moyen de la Méditerranée à Marseille.
- **Piézométrie** : mesure du niveau d'une nappe.
- **Recharge** : apport d'eau à un aquifère par infiltration.
- **Résurgence** : sortie naturelle de l'eau souterraine vers la surface.
- **Senonien** : étage géologique du Crétacé supérieur (Coniacien à Maastrichtien, 89-66 Ma).
- **Vulnérabilité (aquifère)** : sensibilité d'une nappe à une contamination de surface.
- **Zone non saturée** : couche de sol entre la surface et la nappe, partiellement remplie d'eau.

## 24.2. Statistique / ML

- **Backtest walk-forward** : validation temporelle, entraînement passé / test futur, fenêtre glissante.
- **Bagging** : Bootstrap Aggregating — moyenne d'estimateurs sur échantillons bootstrap.
- **Boosting** : entraînement séquentiel d'estimateurs faibles, chacun corrigeant les erreurs.
- **Bootstrap** : tirage avec remise dans un jeu de données.
- **CART** : Classification And Regression Trees — algorithme de base des arbres.
- **Changepoint** : point de changement de régime dans une série temporelle.
- **Cross-validation** : validation croisée par découpage du jeu en plusieurs plis.
- **Data leakage** : fuite d'information du test vers l'entraînement.
- **Decision tree** : arbre de décision — partitionnement récursif.
- **Early stopping** : arrêt anticipé de l'entraînement si pas d'amélioration sur validation.
- **Ensemble model** : combinaison pondérée de plusieurs modèles.
- **Feature engineering** : création de variables explicatives intermédiaires.
- **Feature importance** : mesure de la contribution d'une variable au modèle.
- **Gradient boosting** : boosting orienté par le gradient de la perte.
- **Hyperparamètre** : paramètre fixé avant entraînement (vs paramètre appris).
- **Lag** : valeur décalée d'une série temporelle utilisée comme feature.
- **Learning rate** : taux d'apprentissage, ν dans le boosting.
- **MAE** : Mean Absolute Error.
- **MAPE** : Mean Absolute Percentage Error.
- **MCMC** : Markov Chain Monte Carlo.
- **No Free Lunch** : théorème de Wolpert — aucun algorithme universellement meilleur.
- **Out-of-bag** : échantillon non utilisé par un arbre dans le bootstrap → validation gratuite.
- **Overfitting** : sur-apprentissage, mémorisation du bruit.
- **R²** : coefficient de détermination.
- **Random seed** : graine du générateur pseudo-aléatoire.
- **Regularization L1/L2** : pénalité en norme L1/L2 sur les coefficients ou poids.
- **RMSE** : Root Mean Squared Error.
- **SARIMA** : Seasonal ARIMA.
- **Stacking** : méta-modèle qui combine les sorties de modèles de base.
- **Stationnarité** : invariance statistique dans le temps.
- **Walk-forward** : cf. backtest walk-forward.

## 24.3. Acronymes administratifs et réglementaires

- **ADES** : Accès aux Données sur les Eaux Souterraines.
- **AESN** : Agence de l'Eau Seine-Normandie.
- **BRGM** : Bureau de Recherches Géologiques et Minières.
- **CDC** : Cahier des Charges.
- **CLC** : Corine Land Cover.
- **COFRAC** : COmité FRançais d'ACcréditation.
- **DCE** : Directive Cadre sur l'Eau.
- **ECMWF** : European Centre for Medium-Range Weather Forecasts.
- **ESA** : European Space Agency.
- **IGN** : Institut National de l'Information Géographique et Forestière.
- **NQE** : Norme de Qualité Environnementale.
- **OFB** : Office Français de la Biodiversité.
- **OMS / WHO** : Organisation Mondiale de la Santé.
- **REACH** : Registration, Evaluation, Authorisation and Restriction of Chemicals.
- **SANDRE** : Service d'Administration Nationale des Données et Référentiels sur l'Eau.
- **SDAGE** : Schéma Directeur d'Aménagement et de Gestion des Eaux.
- **SEQ-Eau** : Système d'Évaluation de la Qualité des eaux.
- **STEP** : STation d'ÉPuration.

## 24.4. Acronymes techniques

- **API REST** : Application Programming Interface — REpresentational State Transfer.
- **CLI** : Command Line Interface.
- **CRS** : Coordinate Reference System.
- **CSV** : Comma-Separated Values.
- **DCO** : Demande Chimique en Oxygène.
- **DBO5** : Demande Biochimique en Oxygène à 5 jours.
- **EFB** : Exclusive Feature Bundling (LightGBM).
- **GOSS** : Gradient-based One-Side Sampling (LightGBM).
- **HTTP** : HyperText Transfer Protocol.
- **HMR** : Hot Module Replacement.
- **JSON** : JavaScript Object Notation.
- **MES** : Matières En Suspension.
- **NDVI** : Normalized Difference Vegetation Index.
- **NDWI** : Normalized Difference Water Index.
- **NTU** : Nephelometric Turbidity Unit.
- **NTK** : Azote total Kjeldahl.
- **PEP 621** : Python Enhancement Proposal — pyproject.toml standard.
- **YAML** : Yet Another Markup Language.

## 24.5. Pesticides

- **AMPA** : Acide AminoMéthylPhosphonique — métabolite glyphosate.
- **Atrazine** : herbicide triazine, interdit France 2003.
- **Diuron** : herbicide phénylurée, interdit France 2008.
- **Glyphosate** : herbicide systémique non sélectif (Roundup).
- **Isoproturon** : herbicide phénylurée, restreint 2016.
- **Métolachlore** : herbicide chloroacétamide.
- **Chlortoluron** : herbicide phénylurée.

## 24.6. Métaux lourds DCE

- **Pb** Plomb, **Cd** Cadmium, **Hg** Mercure, **As** Arsenic, **Cr** Chrome, **Cu** Cuivre, **Ni** Nickel, **Zn** Zinc.

---

# 25. ANNEXES — CHIFFRES EXHAUSTIFS

## 25.1. Page de titre rappel

- **Titre** : Vis EauOise — Prédiction multi-modèles de la qualité physico-chimique des eaux de surface du Beauvaisis par Machine Learning appliqué aux données publiques Hub'Eau, Open-Meteo, ADES et SIG.
- **Auteurs** : Paloma Dalice BEYONGOL EMBONG & Arthur DES ROTOURS.
- **MIR S8 — Géosciences et Environnement — Promotion 087 — UniLaSalle Beauvais**.
- **Année** : 2025-2026.
- **Directeur** : Hamilton ARAUJO.
- **Co-encadrants** : Jonathan FLINOIS, Pierre-Evan MEURANT, Réjanne LE BIVIC.

## 25.2. Statistiques descriptives par paramètre (extrait)

| Paramètre | Unité | N mesures | Médiane | Q1 | Q3 | % sous SD |
|---|---|---|---|---|---|---|
| Nitrates | mg/L | 1 521 | 0,75 | 22,20 | 23,37 | 49,00 |
| Orthophosphates | mg/L | 1 530 | 0,010 | 0,090 | 0,127 | 5,82 |
| Ammonium | mg/L | 1 531 | 0,009 | 0,090 | 0,227 | 15,00 |
| Oxygène dissous | mg/L | 1 569 | 2,50 | 11,20 | 10,93 | 15,50 |
| pH | — | 1 565 | 6,00 | 8,10 | 8,06 | 10,20 |
| Conductivité | µS/cm | 1 568 | 73,0 | 692,0 | 718,1 | 1 720 |
| Temp. eau | °C | 1 569 | 0,30 | 7,80 | 8,80 | 24,80 |
| DBO5 | mg/L | 1 526 | 0,50 | 1,50 | 1,63 | 9,40 |
| Glyphosate | µg/L | 714 | 0,002 | 0,020 | 0,587 | 20,00 |
| Atrazine | µg/L | 390 | 0,020 | 0,030 | 0,110 | 4,30 |
| AMPA | µg/L | 656 | 0,002 | 0,050 | 0,042 | 0,181 |

## 25.3. Performance MAE par modèle (extrait)

| Modèle | Type | N séries | MAE médiane | Q1 | Q3 |
|---|---|---|---|---|---|
| LightGBM | global | 1 119 | 156 | 13,9 % | 38,4 |
| XGBoost | global | 1 119 | 175 | 15,6 % | 36,5 |
| RandomForest | global | 1 119 | **442** | **39,5 %** | **29,9** |
| Prophet | local | 1 119 | 171 | 15,3 % | n.d. |
| SARIMA | local | 1 119 | 175 | 15,6 % | n.d. |

## 25.4. Répartition des stations par cours d'eau

| Cours d'eau | Stations | Part |
|---|---|---|
| Petits cours d'eau, fossés, rus | 122 | ~85 % |
| Thérain et affluents (Trye, Laversines) | 10 | ~7 % |
| Bassin Epte/Bresle/Troësne (bordure) | 5 | ~3 % |
| Oise (tronçon Beauvaisis) | 2 | ~1 % |
| Avelon et affluents | 2 | ~1 % |
| Brèche | 2 | ~1 % |
| **Total** | **143** | **100 %** |

## 25.5. Stratégie de réponse aux questions

### Si je ne connais pas la réponse

> *"C'est une question que je n'ai pas explicitement traitée dans le cadre du projet. Voici comment je m'y prendrais pour y répondre : [méthodologie en 2-3 phrases]. Ce serait effectivement une perspective intéressante."*

**Ne jamais inventer une donnée chiffrée.** Dire : *"Je n'ai pas ce chiffre en tête, mais l'ordre de grandeur est de [...]"*.

### Si la question est hostile ou critique

> *"Vous avez raison de soulever ce point. Effectivement, [reformulation]. Voici comment je l'ai géré : [réponse]. Et voici la limite que je reconnais : [limite]."*

Reconnaître les limites = force, pas faiblesse.

### Si la question est trop large

> *"Pour répondre complètement, j'aurais besoin de préciser un point : [demande de clarification]. Voulez-vous que je traite [angle 1] ou [angle 2] ?"*

### Si on demande "Pourquoi ne pas avoir fait X ?"

Trois ressorts :

1. **Choix délibéré** : *"Parce que [raison technique], et le compromis était que [...]"*.
2. **Limite de temps** : *"Par manque de temps dans le cadre du MIR. C'est explicitement listé dans les perspectives."*.
3. **Hors scope** : *"Parce que cela dépasse le cadre que je m'étais fixé."*.

---

**Fin du dossier technique complet.**

> Document de 25 sections, ~12 000 mots. À survoler intégralement avant la soutenance, à utiliser comme référence pendant la phase Q&R. Bonne chance.
