# Script Vidéo MIR — VisEauOise — 180 secondes (±10 s)

> **Version 2 — alignée explicitement sur le CDC `D.EVE194 / Version 6.1`**
>
> **Auteurs** : Paloma Dalice BEYONGOL EMBONG & Arthur DES ROTOURS
> **Encadrant** : Hamilton ARAUJO — UniLaSalle Beauvais
> **Année** : MIR S8 — 2025-2026 — Spécialité Géosciences et Environnement
>
> **Format** : 16:9, 1920×1080, 25 fps — sous-titres FR obligatoires
> **Durée cible** : 180 s (tolérance ±10 s)
> **Cible** : grand public non-géologue (lycéen, citoyen, élu local)

---

## Conformité au CDC — Cartographie des exigences

| Exigence CDC | Bloc(s) couvrant l'exigence | Statut |
|---|---|---|
| **1. Présentation de l'équipe** (noms, rôles) | Bloc 1 (carton-titre) + Bloc 6 (carton final) | ✅ |
| **2. Problématique scientifique** (question, enjeux) | Bloc 2 | ✅ |
| **3. Acquisition des données** (méthodes, types) | Bloc 3 | ✅ |
| **4. Traitement et analyse** (techniques) | Bloc 4 | ✅ |
| **5. Résultats** (graphiques, schémas) | Bloc 5 | ✅ |
| **6. Discussion et ouverture** (limites, perspectives) | Bloc 6 | ✅ |
| **Première image** : titre, étudiants, encadrant, logos UniLaSalle + partenaires | Bloc 1 | ✅ |
| **Format** paysage 16:9 | Spécifié en en-tête | ✅ |
| **Durée 180 s ±10 s** | 180 s exactement | ✅ |
| **Message clair, structuré, accessible** | Vulgarisation grand public | ✅ |
| **Rigueur scientifique** | Chiffres exacts du mémoire | ✅ |
| **Supports visuels** (cartes, graphiques) | LES GATOS sur cartes, graphiques par bloc | ✅ |
| **Son et image de qualité** | Voix off cabine, musique libre de droits, B-roll HD | ✅ |

---

## Principes directeurs de vulgarisation

1. **Un mot technique max par phrase**, systématiquement explicité (« aquifère, c'est-à-dire la nappe d'eau souterraine »).
2. **Analogies concrètes** : Big Data = « empreinte numérique de l'eau » ; ML = « météo de l'eau ».
3. **Rythme** : phrases courtes, débit ~145 mots/min, 2-3 respirations par bloc.
4. **Storytelling** : problème → enquête → solution → ouverture. L'auditeur doit sentir l'enjeu dès 0:20.
5. **Show, don't tell** : chaque chiffre énoncé est appuyé par une visualisation à l'écran.

---

## BLOC 1 — [0:00 → 0:20] — Carton-titre & accroche

### Narration (voix off)

> « Chaque année, en France, près d'**un tiers des cours d'eau** n'atteint pas le bon état écologique. Dans l'Oise, autour de Beauvais, que sait-on vraiment de la qualité de nos rivières ? Et surtout : peut-on **prévoir son évolution** ? »

### Visuel — `[0:00 — 0:05]` Plan d'ouverture

- Plan aérien (drone libre de droits ou Sentinel-2 animé) descendant doucement sur la vallée du Thérain.
- Fondu d'ouverture depuis le noir.

### Visuel — `[0:05 — 0:10]` Macro-rivière

- Gros plan sur l'eau qui coule entre les galets, reflets du ciel, feuilles dans le courant.

### Visuel — `[0:10 — 0:20]` **Carton-titre plein écran** — exigence CDC

```
┌───────────────────────────────────────────────────────────┐
│                                                           │
│                  VIS EAUOISE                  [T32 gras]  │
│                                                           │
│   Prédire la qualité des eaux du Beauvaisis              │
│   par apprentissage automatique               [T18 bleu]  │
│                                                           │
│   Paloma Dalice BEYONGOL EMBONG                           │
│   Arthur DES ROTOURS                          [T16]       │
│                                                           │
│   MIR S8 — Géosciences et Environnement                   │
│   Année universitaire 2025-2026               [T14]       │
│                                                           │
│   Encadrant : Hamilton ARAUJO                             │
│   Co-encadrants : J. FLINOIS, P.-E. MEURANT,              │
│                   R. LE BIVIC                  [T12]      │
│                                                           │
│   [logo UniLaSalle]      [logos partenaires]              │
│                                                           │
└───────────────────────────────────────────────────────────┘
```

**Logos partenaires recommandés** : Spécialité Géosciences et Environnement, et mentions Hub'Eau / Eaufrance / OFB / BRGM / Open-Meteo / Copernicus en bas du carton (T9, discrets).

### Audio

- Musique : ambiance acoustique lente — piano + nappe synthétique douce — BPM ≈ 70, mixage à −18 dB sous la voix.
- Son d'ambiance : bruit d'eau qui coule (rivière), mixé à 20 %.

### Transition

Fondu enchaîné blanc vers le bloc 2.

---

## BLOC 2 — [0:20 → 0:50] — Problématique scientifique & enjeux

### Narration (voix off)

> « L'eau du Beauvaisis, c'est d'abord une ressource invisible : la **craie sénonienne**, un aquifère — autrement dit, une immense réserve d'eau souterraine — qui alimente les robinets de plus de **200 000 habitants**. Mais cette nappe est fragile. Les **nitrates** issus des cultures, les **pesticides** des grandes parcelles, et le **changement climatique** menacent son équilibre. Aujourd'hui, les agences de l'eau mesurent ces polluants **après coup**. Notre question : peut-on les **anticiper six à douze mois à l'avance**, pour agir avant que la pollution n'arrive au robinet ? »

### Visuel — `[0:20 — 0:27]` Coupe géologique animée

- Vue en tranche du sous-sol (motion design) : surface agricole → sol limoneux → craie sénonienne → nappe.
- Flèches bleues animées montrant l'**infiltration**.
- Légende discrète : *« Aquifère de la craie — Beauvaisis »*.

### Visuel — `[0:27 — 0:35]` Split-screen pression vs usage

- Gauche : parcelles agricoles vues du ciel (colza, blé, betterave), pulvérisation.
- Droite : robinet qui coule dans une cuisine.
- Flèche de correspondance animée — *« 6 mois plus tard »*.

### Visuel — `[0:35 — 0:42]` Graphique nitrates 20 ans

- Courbe historique des nitrates sur 20 ans (données Hub'Eau, station 3207220 « LA BRESLE A LANNOY-CUILLERE 1 », cf. figure 3 du mémoire).
- Zone rouge horizontale au seuil **50 mg/L** (norme DCE).

### Visuel — `[0:42 — 0:50]` Trois icônes-clés animées

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   📍 143    │    │   📊  32    │    │   📅  20    │
│  stations   │    │ paramètres  │    │   ans       │
│  Hub'Eau    │    │  suivis     │    │ 2006-2026   │
└─────────────┘    └─────────────┘    └─────────────┘
```

### Ancrages pédagogiques

- Éviter « physico-chimique » → dire **« qualité chimique et physique »**.
- Éviter « DCE » → dire **« loi européenne sur l'eau »**.
- Préserver « nitrates » et « pesticides » : termes connus.

### Audio

- Même nappe musicale — légère montée d'intensité à 0:35.
- SFX : « ping » discret sur l'apparition de chaque chiffre.

### Transition

Zoom avant sur la carte des stations.

---

## BLOC 3 — [0:50 → 1:20] — Acquisition des données

### Narration (voix off)

> « Pour répondre, nous avons collecté une **empreinte numérique de l'eau** sans précédent sur le territoire. Depuis l'API publique **Hub'Eau** — la base nationale des agences de l'eau —, nous avons récupéré **6 millions d'analyses brutes** réalisées par des laboratoires accrédités sur 143 points de mesure. À cela s'ajoutent **vingt ans de pluie et de température** fournis par Open-Meteo, les **niveaux de la nappe** d'ADES, et des **couches satellites** Sentinel-2 pour la végétation. L'ensemble a été compressé de **17 gigaoctets à moins de 300 mégaoctets** — un facteur 60 sans perte d'information utile. »

### Visuel — `[0:50 — 0:58]` Carte interactive animée

- Style Leaflet, fond clair (OpenStreetMap pâle ou tuiles IGN).
- **143 points** s'allument progressivement (un par seconde environ), avec un « ping » sonore discret par dizaine.
- Titre carte : *« Stations Hub'Eau — Zone d'étude — rayon 40 km autour de Beauvais »*.
- **LES GATOS complet** (exigence CDC pour les supports cartographiques) :
  - **L**égende — point bleu = station qualité physico-chimique
  - **É**chelle — barre 0-10 km
  - **S**ystème de coordonnées — RGF93 / Lambert-93
  - **G**rille — graticule WGS 84 par 5'
  - **A**uteurs — *Paloma Dalice BEYONGOL EMBONG & Arthur DES ROTOURS*
  - **T**itre — *Stations qualité physico-chimique — Beauvaisis*
  - **O**rientation — rose des vents Nord
  - **S**ources — *Hub'Eau 2026, BD Carthage IGN*

### Visuel — `[0:58 — 1:05]` Montage séquentiel rapide

Quatre plans de 0,5 à 1 s chacun :

1. Pluviomètre dans un champ.
2. Technicien-laboratoire prélevant un échantillon d'eau dans une rivière.
3. Chromatographe en laboratoire.
4. Image satellite Sentinel-2 en fausses couleurs (NDVI) sur le Beauvaisis.

### Visuel — `[1:05 — 1:12]` Pipeline Python

- Animation « boîte noire » : icônes des 6 étapes du pipeline qui défilent en chaîne, avec leurs noms abrégés :

```
01 stations  →  02 analyses  →  03 météo  →  04 master
                                             ↓
06 ML  ←  05 compression  ←  04c SIG
```

### Visuel — `[1:12 — 1:20]` Compression spectaculaire

- Grand chiffre central : **« 17 Go → 287 Mo »**.
- Barre de progression qui se réduit visuellement (de 100 % à 1,7 %).
- Mention en bas : *« Compression intelligente : déduplication + agrégation mensuelle + Parquet/zstd »*.

### Audio

- Musique : ajout discret d'une rythmique mécanique (~90 BPM) — le « travail de la machine ».
- SFX : bip léger à chaque apparition d'icône.

### Transition

Coupe franche (cut) vers une interface graphique.

---

## BLOC 4 — [1:20 → 1:45] — Traitement et analyse

### Narration (voix off)

> « Ces données brutes deviennent une **table analytique** de plus de 30 000 lignes enrichie d'une cinquantaine de variables explicatives. Puis nous **entraînons cinq modèles d'intelligence artificielle** — LightGBM, XGBoost, Random Forest, Prophet et SARIMA — à reproduire le passé pour deviner l'avenir. La machine compare plus de **1 100 combinaisons** station × paramètre, puis **choisit automatiquement le meilleur modèle pour chaque cas** — exactement comme on choisit la meilleure météo selon la région. »

### Visuel — `[1:20 — 1:26]` Table analytique

- Capture d'écran animée de type Excel/Pandas.
- Colonnes défilant : `station`, `paramètre`, `date`, `valeur`, `lag_1`, `lag_3`, `precip_cum_3m`, `NDVI`, `current_level`…
- Surlignage progressif des nouvelles colonnes calculées (feature engineering).

### Visuel — `[1:26 — 1:33]` Walk-forward backtest

- Schéma animé : frise chronologique sur 20 ans.
- **Pli 1** : zone bleue (0-40 % entraînement) + zone rouge (40-50 % test).
- **Pli 2** : zone bleue (0-50 %) + zone rouge (50-60 %).
- **Pli 3** : zone bleue (0-60 %) + zone rouge (60-70 %).
- Légende : *« 3 plis — entraîner sur le passé, tester sur le futur »*.

### Visuel — `[1:33 — 1:39]` Cinq modèles autour d'un cerveau IA

- Cinq logos/noms en cercle autour d'un cerveau stylisé :
  - LightGBM — Microsoft 2017
  - XGBoost — Chen 2014
  - RandomForest — Breiman 2001
  - Prophet — Meta 2017
  - SARIMA — Box-Jenkins 1970
- Une flèche anime la sélection du « meilleur » pour une station test.

### Visuel — `[1:39 — 1:45]` Bilan numérique

- Texte animé apparaissant ligne par ligne :

```
1 119 combinaisons  ×  5 modèles  ×  3 plis
            =  16 785 entraînements
            →  1 modèle gagnant par cas
```

### Audio

- Rythmique plus soutenue (~105 BPM), toujours sous la voix.
- SFX : son « circuit » sur l'apparition des modèles, « success » discret sur la sélection finale.

### Transition

Fondu enchaîné vers le dashboard final.

---

## BLOC 5 — [1:45 → 2:30] — Résultats principaux

### Narration (voix off)

> « Résultat : un **tableau de bord interactif** qui prédit l'évolution de 32 polluants sur chaque station, à 6 et 12 mois. **Random Forest** l'emporte dans **41 %** des cas, **Prophet** dans **28 %**. Pour **35 %** des séries, nos prédictions atteignent une **confiance haute** — une erreur moyenne inférieure à 10 % de la valeur typique. Concrètement, on peut alerter **six mois à l'avance** qu'une station du bassin du Thérain risque un dépassement du seuil nitrate, laissant le temps aux acteurs locaux — agriculteurs, collectivités, agence de l'eau — de réagir. »

### Visuel — `[1:45 — 1:53]` Screen-recording du dashboard

- Capture fluide de `analyse.html`.
- Curseur jaune vif anime la navigation : clic sur une station du Thérain, ouverture des onglets *Carte → Chroniques → Prédictions → Comparaison modèles*.

### Visuel — `[1:53 — 2:02]` Graphique de prédiction

- Gros plan sur un graphique Chart.js :
  - **Courbe grise** : historique mesuré 2006-2026.
  - **Zone bleu clair** : intervalle de confiance (basse-haute).
  - **Courbe bleu foncé** : prédiction centrale 2026-2027.
  - **Ligne rouge horizontale** : seuil DCE (50 mg/L pour les nitrates).
- Le futur « se dessine » à droite de l'écran, au rythme de la voix off.

### Visuel — `[2:02 — 2:12]` Camembert des modèles gagnants

```
        Random Forest       41 %    (462 / 1119)
        Prophet             28 %    (312 / 1119)
        XGBoost             16 %    (182 / 1119)
        LightGBM            15 %    (163 / 1119)
        SARIMA               0 %    (garde-fou)
```

- Animation : chaque tranche apparaît avec un compteur incrémental.

### Visuel — `[2:12 — 2:20]` Jauge de confiance tripartite

- Trois aiguilles animées qui se déploient en éventail :
  - **Vert** — Confiance haute : **35 %** (388 séries) — MAE < 10 % de la moyenne
  - **Orange** — Confiance moyenne : **24 %** (271 séries) — MAE 10 à 25 %
  - **Rouge** — Confiance limitée : **41 %** (460 séries) — MAE > 25 %

### Visuel — `[2:20 — 2:30]` Mini-scénario d'alerte

- Une pastille rouge apparaît sur la carte : *« Alerte Nitrate — Station Thérain aval — dépassement probable à 6 mois »*.
- Trois icônes utilisateurs s'allument autour avec une flèche de notification :
  - 🌾 Agriculteur
  - 🏛️ Mairie / collectivité
  - 🧪 Technicien Agence de l'eau

### Audio

- Musique : montée émotionnelle, cordes discrètes, climax à 2:15.
- SFX : « ding » d'alerte sur la pastille rouge finale.

### Transition

Fondu au noir partiel (20 %).

---

## BLOC 6 — [2:30 → 3:00] — Discussion, limites & perspectives

### Narration (voix off)

> « Bien sûr, nos modèles ont des **limites**. Ils dépendent de la densité des mesures disponibles, et certains polluants — micro-pesticides, métaux lourds — restent difficiles à prévoir. Nous n'intégrons pas encore les **débits des rivières**, ni les **rejets accidentels**. Les perspectives sont multiples : enrichir les données avec des **capteurs en temps réel**, **étendre** la méthode à toute l'agence Seine-Normandie, **coupler** avec un modèle physique — et surtout **ouvrir** nos prédictions aux citoyens, aux élus, aux agriculteurs. L'eau du Beauvaisis mérite qu'on la regarde non plus seulement en regardant derrière — mais en regardant **devant**. »

### Visuel — `[2:30 — 2:38]` Triptyque perspectives

Trois cadres animés, côte à côte :

| Cadre 1 | Cadre 2 | Cadre 3 |
|---|---|---|
| Capteur IoT flottant sur une rivière | Carte de l'Agence de l'eau Seine-Normandie qui se déploie | Citoyen, agricultrice, élu consultant le dashboard sur tablette |

### Visuel — `[2:38 — 2:48]` Plan large « regarder devant »

- Plan drone large : rivière + champs + village du Beauvaisis, golden hour.
- Drone qui recule doucement pour ouvrir le cadre.
- Citation incrustée, police serif élégante :

> *« Regarder l'eau en regardant devant. »*

### Visuel — `[2:48 — 3:00]` **Carton de fin** — exigence CDC (équipe + remerciements)

```
┌───────────────────────────────────────────────────────────┐
│                                                           │
│                       Merci.                  [T32]       │
│                                                           │
│        Projet  VIS EAUOISE — MIR S8 2025-2026             │
│                                                           │
│   Paloma Dalice BEYONGOL EMBONG                           │
│   Arthur DES ROTOURS                          [T16]       │
│                                                           │
│   Encadrant : Hamilton ARAUJO                             │
│   Co-encadrants : J. FLINOIS, P.-E. MEURANT,              │
│                   R. LE BIVIC                  [T12]      │
│                                                           │
│   UniLaSalle Beauvais — Géosciences & Environnement       │
│                                                           │
│   Code & données ouvertes :                               │
│   github.com/[À COMPLÉTER]                    [T10]       │
│                                                           │
│   Crédits :  Hub'Eau — Eaufrance — OFB — BRGM ADES        │
│              Open-Meteo — ESA Sentinel-2 — Copernicus     │
│              IGN BD Carthage                  [T9]        │
│                                                           │
│   [logo UniLaSalle]  [Géosciences & Env.]  [partenaires]  │
│                                                           │
└───────────────────────────────────────────────────────────┘
```

### Audio

- Musique : résolution harmonique, retour au piano seul, fondu lent vers le silence à 2:58.
- Dernier son : discret clapotis d'eau, puis silence 0,5 s avant le fondu noir final.

---

# Annexe A — Comptage précis des mots par bloc

| Bloc | Durée | Narration (mots) | Débit (mots/min) |
|---|---|---|---|
| 1 — Accroche & titre | 20 s | ~42 | 126 |
| 2 — Problématique | 30 s | ~78 | 156 |
| 3 — Acquisition | 30 s | ~80 | 160 |
| 4 — Traitement | 25 s | ~62 | 149 |
| 5 — Résultats | 45 s | ~108 | 144 |
| 6 — Discussion & ouverture | 30 s | ~75 | 150 |
| **Total** | **180 s** | **~445 mots** | **~148 mots/min** |

Débit cible : 145-150 mots/min — optimal pour la compréhension orale (référence INA/CSA : 150-160 mots/min pour un journal télévisé, 120-140 pour une vulgarisation jeunesse).

---

# Annexe B — Checklist de tournage & post-production

| Élément | Statut | Remarque |
|---|---|---|
| Script validé par Hamilton ARAUJO | ☐ | Validation préalable obligatoire |
| Voix off — cabine ou micro cardioïde de qualité | ☐ | Débit ~148 mots/min |
| Sous-titres FR synchronisés (SRT ou VTT) | ☐ | **Obligatoire** pour l'accessibilité |
| Musique libre de droits (YouTube Audio Library, Epidemic Sound, Artlist) | ☐ | Vérifier licence académique |
| Plans drone libres de droits ou auto-produits | ☐ | Respecter la réglementation DGAC catégorie ouverte A1/A3 |
| Captures dashboard en 1080p minimum | ☐ | Zoom ≥ 125 %, curseur visible |
| Cartes avec **LES GATOS** complet | ☐ | Légende, Échelle, Système, Grille, Auteurs, Titre, Orientation, Sources |
| Logos UniLaSalle + Géosciences & Environnement validés | ☐ | Charte graphique 2025 |
| Crédits finaux exhaustifs (Hub'Eau, Open-Meteo, etc.) | ☐ | Obligation open-data |
| Export final MP4 H.264, 1080p25, ≤ 200 Mo | ☐ | Pour dépôt Moodle |
| Version 720p de secours pour streaming | ☐ | Optionnel |
| Test de lecture sur trois plateformes différentes | ☐ | YouTube, VLC, Quicktime |

---

# Annexe C — Glossaire express pour la voix off

| Terme technique | Substitution grand public |
|---|---|
| Aquifère | « nappe d'eau souterraine » |
| Physico-chimique | « chimique et physique » |
| DCE | « loi européenne sur l'eau » |
| Machine Learning / ML | « intelligence artificielle » |
| Backtest walk-forward | « test sur le passé pour vérifier que la prédiction aurait été juste » |
| MAE | « erreur moyenne » |
| Feature engineering | « calcul de variables intermédiaires » |
| NDVI | « indice de végétation vu du satellite » |
| Piézométrie | « hauteur de la nappe » |
| Nitrates / Pesticides | (à conserver tels quels — connus du grand public) |

---

# Annexe D — Suggestions de B-roll libre de droits

| Source | Usage | Lien-type |
|---|---|---|
| **Pexels / Pixabay / Coverr** | Rivières, campagne, agriculture | pexels.com/search/water |
| **Sentinel Hub EO Browser** | Captures Sentinel-2 sur la zone | apps.sentinel-hub.com/eo-browser |
| **Hub'Eau & Open-Meteo** | Captures portails (avec mention) | hubeau.eaufrance.fr |
| **Photos auto-produites** | Prélèvements terrain | Autorisation des personnes filmées si visibles |
| **Logo UniLaSalle** | Charte officielle | charte graphique 2025 |

---

# Annexe E — Version courte 60 s (teaser réseaux sociaux — optionnel)

Si un teaser 60 s est demandé pour Instagram/LinkedIn, fusionner :

- Bloc 1 intégral — **20 s**
- Bloc 2 condensé — **15 s** : *« Dans le Beauvaisis, nitrates et pesticides menacent nos rivières. Peut-on les anticiper ? »*
- Bloc 5 condensé — **15 s** : *« Notre plateforme VisEauOise prédit la qualité de 32 polluants sur 143 stations, à 6 et 12 mois. Confiance haute pour 35 % des séries. »*
- Bloc 6 carton final — **10 s**

---

# Annexe F — Critères d'évaluation CDC ↔ Bloc(s) de réponse

| Critère CDC | Réponse vidéo | Bloc concerné |
|---|---|---|
| **Structuration** (organisation logique, progression fluide, synthèse efficace) | Plan en 6 blocs strictement narratifs, transitions fondu/cut explicites | Tous |
| **Présentation de l'équipe et projet** | Carton-titre + carton de fin avec noms, rôles, encadrement | Blocs 1 & 6 |
| **Méthodes et données** | Pipeline 4 sources + compression + 5 modèles ML détaillés | Blocs 3 & 4 |
| **Résultats et interprétation** | Distribution modèles, jauge confiance, mini-scénario alerte | Bloc 5 |
| **Ouverture / perspectives** | Triptyque IoT, extension, dialogue territorial | Bloc 6 |
| **Qualité audiovisuelle** | Cabine voix off + LES GATOS + sous-titres + crédits exhaustifs | Annexes B & D |

---

**Fin du script — Durée totale : 3:00 — Conforme CDC D.EVE194 v6.1.**

> *Document à relire par Hamilton ARAUJO avant production. Les sections `[À COMPLÉTER]` doivent être renseignées avant l'enregistrement définitif de la voix off.*
