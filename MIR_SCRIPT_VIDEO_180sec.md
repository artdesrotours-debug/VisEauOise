# MIR S8 — VisEauOise — Script vidéo de vulgarisation (3 minutes)

**Projet** : VisEauOise — Plateforme de prédiction de la qualité des eaux de surface du Beauvaisis
**Format** : Vidéo 180 secondes, vulgarisation grand public (niveau lycéen / citoyen non-géologue)
**Cadrage** : 16:9, 1920×1080, 25 fps — sous-titres français obligatoires
**Auteur** : [À COMPLÉTER : Prénom NOM de l'étudiant]
**Encadrant UniLaSalle** : [À COMPLÉTER : Prénom NOM de l'encadrant]
**Année universitaire** : 2025-2026 — MIR S8 Géosciences et Environnement — UniLaSalle Beauvais

---

## Principes directeurs de vulgarisation

1. **Langage simple** : un mot technique maximum par phrase, systématiquement explicité (ex. « aquifère, c'est-à-dire la nappe d'eau souterraine »).
2. **Analogies concrètes** : comparer les concepts à des objets du quotidien (Big Data = « empreinte d'eau », modèles ML = « météo de l'eau »).
3. **Rythme** : phrases courtes, voix posée, débit ~150 mots/min, 2-3 respirations par bloc.
4. **Storytelling** : problème → enquête → solution → ouverture. L'auditeur doit ressentir l'enjeu dès les 20 premières secondes.
5. **Show, don't tell** : chaque affirmation chiffrée est appuyée par une visualisation à l'écran.

---

## Bloc 1 — [0:00 → 0:20] — Accroche et titre

### Narration (voix off)
> « Chaque année, en France, près d'un tiers des cours d'eau n'atteint pas le bon état écologique. Dans l'Oise, autour de Beauvais, que sait-on vraiment de la qualité de nos rivières ? Et surtout : pouvons-nous prévoir son évolution ? »

### Visuel à l'écran
- **0:00-0:05** : Plan aérien (drone libre de droits ou image satellite Sentinel-2) de la vallée du Thérain, descente douce vers un méandre. Fondu d'ouverture depuis le noir.
- **0:05-0:10** : Gros plan macro sur l'eau qui coule entre les galets, reflets du ciel, quelques feuilles qui passent dans le courant.
- **0:10-0:20** : Apparition en surimpression du **carton-titre** plein écran :
  - Ligne 1 (T32, gras, noir) : **VisEauOise**
  - Ligne 2 (T18, bleu profond) : *Prédire la qualité des eaux du Beauvaisis par apprentissage automatique*
  - Ligne 3 (T14) : [À COMPLÉTER : Prénom NOM] — MIR S8 2025-2026
  - Ligne 4 (T12) : Encadrant : [À COMPLÉTER]
  - Coin inférieur gauche : **logo UniLaSalle Beauvais**
  - Coin inférieur droit : **logo de la formation Géosciences et Environnement**

### Audio
- Musique : ambiance acoustique lente, piano + nappe synthétique douce (BPM ~70), -18 dB sous la voix.
- Son d'ambiance : bruit d'eau qui coule (rivière, mixage 20 %).

### Transition
Fondu enchaîné blanc vers le bloc 2.

---

## Bloc 2 — [0:20 → 0:50] — Problématique scientifique et enjeux

### Narration (voix off)
> « L'eau du Beauvaisis, c'est d'abord une ressource invisible : la **craie sénonienne**, un aquifère — autrement dit, une immense réserve d'eau souterraine — qui alimente les robinets de plus de 100 000 habitants. Mais cette nappe est fragile. Les **nitrates** issus des cultures, les **pesticides**, et le **changement climatique** menacent son équilibre. Aujourd'hui, les agences de l'eau mesurent ces polluants **après coup**. Notre question : peut-on les **anticiper** six à douze mois à l'avance, pour agir avant que la pollution n'arrive au robinet ? »

### Visuel à l'écran
- **0:20-0:27** : Coupe géologique animée (motion design) — vue en tranche du sous-sol : surface agricole → sol → craie sénonienne → nappe phréatique. Flèches bleues animées montrant l'infiltration.
- **0:27-0:35** : Split-screen :
  - Gauche : parcelles agricoles vues du ciel (colza, blé), pulvérisation.
  - Droite : robinet qui coule dans une cuisine.
  Flèche de correspondance « 6 mois plus tard ».
- **0:35-0:42** : Graphique animé : courbe historique des nitrates sur 20 ans (données issues de Hub'Eau) avec zone rouge « dépassement seuil 50 mg/L ».
- **0:42-0:50** : Apparition progressive de trois icônes clés avec chiffres animés qui défilent :
  - **143** stations de mesure
  - **32** paramètres suivis
  - **20 ans** d'historique (2006 → 2026)

### Audio
- Même nappe musicale, légère montée d'intensité à 0:35.
- SFX : léger « ping » sur l'apparition de chaque chiffre.

### Ancrages pédagogiques
- Éviter « physico-chimie » → dire **« qualité chimique et physique »**.
- Éviter « paramètre DCE » → dire **« polluant ou indicateur suivi par la loi européenne »**.

### Transition
Zoom avant sur une des stations cartographiées.

---

## Bloc 3 — [0:50 → 1:20] — Acquisition des données

### Narration (voix off)
> « Pour répondre, nous avons collecté une **empreinte numérique de l'eau** sans précédent sur le territoire. Depuis l'API publique **Hub'Eau** — la base de données nationale des agences de l'eau —, nous avons récupéré **30 000 analyses** réalisées par des laboratoires accrédités sur 143 points de mesure. À cela s'ajoutent **vingt ans de pluie et de température** fournies par Open-Meteo, et des **couches satellites** de végétation et d'occupation du sol. L'ensemble a été compressé de **17 gigaoctets à moins de 300 mégaoctets**, soit un facteur 60. »

### Visuel à l'écran
- **0:50-0:58** : Carte interactive animée (style Leaflet, fond clair) du Beauvaisis avec **143 points** qui s'allument progressivement, un par un, avec un « ping » sonore discret. Titre de carte en haut : *Stations Hub'Eau — Zone d'étude*.
  - LES GATOS : Légende (point bleu = station qualité), Échelle (0-10 km), Système (RGF93 Lambert-93), Grille (coordonnées UTM), Auteur ([À COMPLÉTER]), Titre, Orientation (rose des vents nord), Source (Hub'Eau 2026).
- **0:58-1:05** : Montage séquentiel rapide (0,5 s par plan) :
  - Pluviomètre
  - Technicien en chemise blanche prélevant un échantillon d'eau
  - Chromatographe en laboratoire
  - Capture satellite Sentinel-2 (fausses couleurs NDVI).
- **1:05-1:12** : Animation « boîte noire » → pipeline Python : icônes des 6 scripts du projet (01 → 06) qui défilent, avec les noms abrégés (*stations, analyses, météo, master table, SIG, ML*).
- **1:12-1:20** : Grand chiffre à l'écran : **« 17 Go → 287 Mo »** avec une barre de progression qui se réduit en visuel, et la mention *compression intelligente par parquet + zstd*.

### Audio
- Musique : ajout discret d'une rythmique en arrière-plan (tick mécanique, ~90 BPM), pour évoquer le « travail de la machine ».
- SFX : bip léger à chaque apparition d'icône.

### Transition
Coupe franche (cut) vers une interface graphique.

---

## Bloc 4 — [1:20 → 1:45] — Traitement et analyse

### Narration (voix off)
> « Ces données brutes deviennent une **table analytique** de plus de 30 000 lignes. Puis nous **entraînons** cinq modèles d'intelligence artificielle — LightGBM, XGBoost, Random Forest, Prophet et SARIMA — à reproduire le passé pour deviner l'avenir. La machine compare plus de **1 100 combinaisons** station × paramètre, puis choisit **automatiquement le meilleur modèle pour chaque cas** — exactement comme on choisit la meilleure météo selon la région. »

### Visuel à l'écran
- **1:20-1:26** : Capture d'écran animée d'un tableau (style Excel/Pandas) : colonnes défilant (station, paramètre, date, valeur, nitrate_lag3, pluie_30j, NDVI…). Surlignage progressif des nouvelles colonnes « calculées » (feature engineering).
- **1:26-1:33** : Schéma animé du **walk-forward backtest** : frise chronologique bleue (entraînement) qui avance progressivement, suivie d'une zone rouge (test), le tout sur 3 fenêtres consécutives. Légende : *3 folds — entraîner sur le passé, tester sur le futur*.
- **1:33-1:39** : Cinq logos / noms de modèles apparaissent en cercle autour d'un cerveau stylisé, puis une flèche anime la sélection du « meilleur » pour une station donnée.
- **1:39-1:45** : Texte à l'écran, apparition progressive : **« 1 119 combinaisons × 5 modèles = 5 595 backtests »**, puis s'anime en **« → 1 modèle gagnant par cas »**.

### Audio
- Rythmique plus soutenue (BPM ~105), toujours sous la voix.
- SFX : son « circuit » sur l'apparition des modèles, « success » discret sur la sélection finale.

### Transition
Fondu enchaîné vers le dashboard final.

---

## Bloc 5 — [1:45 → 2:30] — Résultats principaux

### Narration (voix off)
> « Résultat : un **tableau de bord interactif** qui prédit l'évolution de 32 polluants sur chaque station, à 6 et 12 mois. **Random Forest** l'emporte dans 41 % des cas, **Prophet** dans 28 %. Pour 35 % des combinaisons, nos prédictions atteignent une précision élevée — une erreur moyenne inférieure à 10 %. Concrètement, on peut par exemple alerter **six mois à l'avance** qu'une station du bassin du Thérain risque un dépassement du seuil nitrate, laissant le temps aux acteurs locaux — agriculteurs, collectivités, agence de l'eau — de réagir. »

### Visuel à l'écran
- **1:45-1:53** : Screen-recording fluide du **dashboard analyse.html** : on clique sur une station, on navigue entre les 5 onglets (Carte, Chroniques, Prédictions, Comparaison modèles, Méthodologie). Curseur animé en jaune vif pour guider le regard.
- **1:53-2:02** : Gros plan sur un **graphique de prédiction** : courbe historique (gris), zone d'incertitude (bleu clair), courbe prédite (bleu foncé), seuil DCE (ligne rouge horizontale). Le futur « se dessine » à droite de l'écran, au rythme de la narration.
- **2:02-2:12** : **Camembert animé** des modèles gagnants (RF 41 % / Prophet 28 % / XGB 16 % / LGBM 15 %). Chaque tranche apparaît avec le nom du modèle, puis un pourcentage qui monte en compteur.
- **2:12-2:20** : **Jauge de confiance** tripartite :
  - Vert : **35 %** (confiance élevée — MAE < 10 % de la moyenne)
  - Orange : **24 %** (confiance moyenne — 10-25 %)
  - Rouge : **41 %** (confiance limitée — > 25 %).
  Les aiguilles animées se déploient en éventail.
- **2:20-2:30** : Mini-scénario illustratif : une pastille rouge « Alerte Nitrate — Station du Thérain aval — dépassement probable dans 6 mois » apparaît sur la carte, puis trois icônes utilisateurs (agriculteur, mairie, technicien agence de l'eau) s'allument autour d'elle avec une flèche de notification.

### Audio
- Musique : montée émotionnelle, cordes discrètes, climax à 2:15.
- SFX : « ding » d'alerte sur la pastille rouge finale.

### Transition
Léger fondu au noir partiel (20 %).

---

## Bloc 6 — [2:30 → 3:00] — Discussion, limites et perspectives

### Narration (voix off)
> « Bien sûr, nos modèles ont des **limites** : ils dépendent de la densité des mesures disponibles, et certains micro-polluants émergents restent difficiles à prévoir. Les perspectives sont multiples : **enrichir** les données avec des capteurs en temps réel, **étendre** la méthode à toute l'Agence de l'eau Seine-Normandie, et surtout **ouvrir** nos prédictions aux citoyens, aux élus et aux agriculteurs pour nourrir un dialogue territorial éclairé. L'eau du Beauvaisis mérite qu'on la regarde non plus seulement en regardant derrière — mais en regardant **devant**. »

### Visuel à l'écran
- **2:30-2:38** : Triptyque animé (trois cadres côte à côte) :
  - Cadre 1 : capteur IoT flottant sur une rivière (icône + photo)
  - Cadre 2 : carte de l'Agence de l'eau Seine-Normandie qui se déploie au-delà du Beauvaisis
  - Cadre 3 : silhouettes d'un citoyen, d'un agriculteur et d'une élue consultant le dashboard sur une tablette.
- **2:38-2:48** : Plan large d'un paysage du Beauvaisis (rivière + champs + village), golden hour, drone qui recule doucement pour ouvrir le cadre. Citation incrustée, police serif élégante :
  > *« Regarder l'eau en regardant devant. »*
- **2:48-3:00** : **Carton de fin** centré sur fond bleu profond :
  - Ligne 1 (T32) : **Merci.**
  - Ligne 2 (T16) : Projet **VisEauOise** — [À COMPLÉTER : Prénom NOM]
  - Ligne 3 (T12) : Encadrant : [À COMPLÉTER] — UniLaSalle Beauvais — MIR S8 2025-2026
  - Ligne 4 (T10) : Code & données : github.com/[À COMPLÉTER] — Licence open-data
  - Ligne 5 (T10, tout petit) : Crédits : Hub'Eau, Open-Meteo, Copernicus Sentinel-2, BRGM ADES, IGN BD Carthage.
  - Logos : UniLaSalle, Géosciences et Environnement, partenaires éventuels.

### Audio
- Musique : résolution harmonique, retour au piano seul, fondu lent vers le silence à 2:58.
- Dernier son : discret clapotis d'eau, puis silence 0,5 s avant le fondu noir final.

---

## Annexe A — Checklist de tournage & post-production

| Élément | Statut | Remarque |
|---|---|---|
| Script validé par l'encadrant | ☐ | [À COMPLÉTER] |
| Voix off enregistrée en cabine ou micro cardioïde | ☐ | Débit ~150 mots/min |
| Sous-titres FR synchronisés (SRT ou VTT) | ☐ | Obligatoire pour l'accessibilité |
| Musique libre de droits (YouTube Audio Library / Epidemic Sound) | ☐ | Vérifier la licence commerciale/académique |
| Plans drone libres de droits ou auto-produits | ☐ | Respecter la réglementation DGAC |
| Captures dashboard en 1080p minimum | ☐ | Zoom ≥ 125 %, curseur visible |
| Cartes avec LES GATOS complet | ☐ | Légende, Échelle, Système, Grille, Auteur, Titre, Orientation, Source |
| Logos UniLaSalle validés (charte graphique) | ☐ | Version officielle 2025 |
| Crédits finaux exhaustifs (Hub'Eau, Open-Meteo, etc.) | ☐ | Obligation open-data |
| Export final MP4 H.264, 1080p25, ≤ 200 Mo | ☐ | Pour dépôt Moodle |
| Version alternative 720p pour streaming | ☐ | Optionnel |

---

## Annexe B — Comptage précis des mots par bloc

| Bloc | Durée | Narration (mots) | Débit (mots/min) |
|---|---|---|---|
| 1 — Accroche | 20 s | ~40 | 120 |
| 2 — Problématique | 30 s | ~75 | 150 |
| 3 — Acquisition | 30 s | ~75 | 150 |
| 4 — Traitement | 25 s | ~60 | 144 |
| 5 — Résultats | 45 s | ~110 | 147 |
| 6 — Discussion | 30 s | ~75 | 150 |
| **Total** | **180 s** | **~435 mots** | **~145 mots/min** |

Ce débit de 145 mots/minute est optimal pour la compréhension orale (référence INA/CSA : 150-160 mots/min pour un JT, 120-140 pour la vulgarisation jeunesse).

---

## Annexe C — Glossaire express pour la voix off (si besoin d'adaptation)

- **Aquifère** → « nappe d'eau souterraine »
- **DCE** → « loi européenne sur l'eau »
- **Physico-chimique** → « chimique et physique »
- **Machine Learning / ML** → « intelligence artificielle »
- **Backtest walk-forward** → « test sur le passé pour vérifier que la prédiction aurait été juste »
- **MAE** → « erreur moyenne »
- **Nitrates** → garder tel quel, très connu du grand public
- **Pesticides** → garder tel quel
- **Feature engineering** → « calcul de variables intermédiaires »
- **NDVI** → « indice de végétation vu du satellite »

---

## Annexe D — Suggestions de B-roll libre de droits

- **Pexels / Pixabay / Coverr** : vidéos de rivières, nappes, campagne française.
- **Sentinel Hub EO Browser** : captures satellite Sentinel-2 sur la zone (export libre).
- **Open-Meteo & Hub'Eau** : captures d'écran des portails (avec mention de la source).
- **Photos auto-produites** : prélèvements sur le terrain par l'étudiant (avec autorisation des personnes filmées si visibles).

---

## Annexe E — Version courte 60 s (optionnelle, teaser réseaux sociaux)

Si un teaser 60 s est demandé en complément pour Instagram/LinkedIn, fusionner :
- Bloc 1 (intégral — 20 s)
- Bloc 2 (condensé — 15 s) : *« Dans le Beauvaisis, nitrates et pesticides menacent nos rivières. Peut-on les anticiper ? »*
- Bloc 5 (condensé — 15 s) : *« Notre plateforme VisEauOise prédit la qualité de 32 polluants sur 143 stations, 6 à 12 mois à l'avance. »*
- Bloc 6 (carton final — 10 s).

---

**Fin du script — Durée totale : 3:00.**
**Prêt pour tournage / voix off / montage.**

> *Document à relire par l'encadrant avant production. Les sections `[À COMPLÉTER]` doivent être renseignées avant l'enregistrement définitif de la voix off.*
