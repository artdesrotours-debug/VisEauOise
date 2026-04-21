# Design — Indicateur de fiabilité par station + fix série temporelle

**Date** : 2026-04-21
**Auteur** : Art des Rotours
**Contexte** : `C:\VisEauOise` — dashboard HTML `dashboard/analyse.html`, page Exploration.

---

## 1. Problèmes à résoudre

### 1.1 Bug graphique série temporelle
Dans l'onglet **Exploration**, le graphe `chartHistorique` affiche des points isolés sans ligne continue, **sur toutes les stations**, y compris celles ayant beaucoup de mesures. Cela nuit à la lecture des tendances.

### 1.2 Absence d'indicateur de fiabilité
Aucune indication visuelle ne permet à l'utilisateur de juger **si les données d'une station sont suffisantes et pertinentes** pour en tirer des conclusions ou pour fiabiliser une prédiction. Les utilisateurs choisissent des stations au hasard et peuvent s'appuyer sur des données trop pauvres sans le savoir.

---

## 2. Objectifs

1. Rétablir une ligne continue sur le graphe série temporelle tout en conservant la visualisation des vraies coupures de mesure.
2. Calculer un **score de fiabilité par station** (0–100 points), basé sur 5 critères métier.
3. Afficher ce score de façon cohérente dans tout le dashboard (select, stat-card, classement).

---

## 3. Diagnostic du bug graphique

Dans `dashboard/analyse.html`, fonction `drawHistorique()` (ligne ~906), le dataset Chart.js utilise :

```js
datasets: [{
  ...
  spanGaps: false,
}]
```

L'agrégation `buildMonthlyTimeline()` produit un tableau de 240 points (20 ans × 12 mois) avec `null` pour les mois sans mesure. Avec `spanGaps: false`, Chart.js interrompt la ligne à chaque `null` — même pour une station avec 5 000 mesures, il est rare qu'aucun mois ne soit vide, donc la ligne se casse constamment.

### Fix

Passer à `spanGaps: true`. Le plugin `gapShader` (déjà présent dans le code) dessine en fond gris les coupures ≥ 3 mois consécutifs, donc les vraies zones sans données restent visuellement marquées. Résultat :
- Ligne continue sur les zones bien couvertes.
- Zones grises en fond pour signaler les longues interruptions.
- Points (`pointRadius: 2.5`) conservés aux mois réellement mesurés.

Aucune autre modification de la fonction n'est nécessaire.

---

## 4. Architecture du scoring

### 4.1 Nouveau script de pipeline

**Fichier** : `scripts/08_export_station_quality.py`

**Entrées** :
- `data/processed/master_table.csv` (source principale — contient toutes les mesures par station/paramètre/date)
- `dashboard/config.json` (liste canonique des 32 paramètres surveillés, pour le critère Couverture)

**Sortie** : `dashboard/station_quality.json`

**Fréquence d'exécution** : après `05_compresser_analyses_v2.py` ou `04c_integrer_sig_master.py` (après toute mise à jour du master). Ajouté comme étape dans le README, section "Pipeline d'exécution".

### 4.2 Format JSON

```json
{
  "generated_at": "2026-04-21",
  "weights": {
    "volume": 0.25,
    "coverage": 0.25,
    "recency": 0.20,
    "regularity": 0.20,
    "depth": 0.10
  },
  "stations": {
    "03140500": {
      "score": 82,
      "grade": "A",
      "stars": 5,
      "color": "green",
      "criteria": {
        "volume":     {"value": 3240,      "score": 90,  "label": "3 240 mesures"},
        "coverage":   {"value": 25,        "score": 78,  "label": "25 / 32 paramètres"},
        "recency":    {"value": "2025-11", "score": 100, "label": "Mesure récente (< 6 mois)"},
        "regularity": {"value": 0.82,      "score": 82,  "label": "Régularité bonne"},
        "depth":      {"value": 18,        "score": 90,  "label": "18 ans d'historique"}
      }
    }
  }
}
```

### 4.3 Chargement côté dashboard

Dans `loadConfig()` (analyse.html:596), ajouter en parallèle du `config.json` existant :

```js
const [cfgRes, qualRes] = await Promise.all([
  fetch('./config.json', {cache: 'no-store'}),
  fetch('./station_quality.json', {cache: 'no-store'})
]);
// config.json est obligatoire ; station_quality.json est optionnel (dashboard fonctionne sans)
window.QUALITY = qualRes.ok ? (await qualRes.json()) : {stations: {}};
```

Si le JSON manque, un `console.warn` informe le développeur ; aucune erreur utilisateur n'est affichée et le dashboard reste fonctionnel sans étoiles.

---

## 5. Formule du score composite

### 5.1 Les 5 critères

| Critère | Poids | Mesure | Barème (valeur → score) |
|---|---|---|---|
| **Volume** | 25 % | Nb total de mesures toutes params confondues | [0,100)=0 ; [100,500)=25 ; [500,2000)=50 ; [2000,5000)=75 ; ≥5000=100 |
| **Couverture paramètres** | 25 % | Nb paramètres distincts mesurés / 32 | [0,5)=0 ; [5,10)=30 ; [10,20)=60 ; [20,30)=85 ; ≥30=100 |
| **Récence** | 20 % | Âge de la dernière mesure valide | ≥5 ans=0 ; [2,5) ans=40 ; [1,2) ans=70 ; [6,12) mois=90 ; <6 mois=100 |
| **Régularité** | 20 % | Part de mois actifs (≥1 mesure) entre 1ère et dernière mesure | [0,20) %=0 ; [20,40) %=40 ; [40,60) %=70 ; ≥60 %=100 |
| **Profondeur historique** | 10 % | Nb d'années entre 1ère et dernière mesure | <1=0 ; [1,3)=30 ; [3,10)=70 ; ≥10=100 |

**Justification des poids** :
- Volume + Couverture = 50 % → informations essentielles (a-t-on assez de données et assez de paramètres ?)
- Récence + Régularité = 40 % → qualité temporelle (une station avec 5 000 mesures stoppée en 2012 ne vaut rien pour 2026)
- Profondeur = 10 % → bonus utile pour la saisonnalité ML mais moins critique que la récence

### 5.2 Score composite final

```
score = Σ (poids_critère × score_critère)  // ∈ [0, 100]
```

### 5.3 Mapping score → affichage

| Score | Étoiles | Grade | Couleur (badge/pastille) | Sens |
|---|---|---|---|---|
| ≥80    | ★★★★★ | A | vert foncé (#1E8E3E) | Excellente — fiable pour analyses et ML |
| [60,80)| ★★★★☆ | B | vert (#34A853) | Bonne |
| [40,60)| ★★★☆☆ | C | orange (#F9AB00) | Moyenne — interpréter avec prudence |
| [20,40)| ★★☆☆☆ | D | rouge clair (#EA8600) | Faible — trop peu ou trop ancien |
| [0,20) | ★☆☆☆☆ | E | rouge (#D93025) | Critique — quasi inutilisable |

---

## 6. Intégration UI

### 6.1 Badge étoiles dans les `<select>` Station

**Cible** : 5 selects synchronisés — `selStation`, `compStation`, `corrStation`, `predStation`, `navStation`.

**Modification** dans `populateSelect()` (analyse.html:740) :

```js
groups.get(gk).forEach(s => {
  const q = window.QUALITY?.stations?.[s.code];
  const stars = q ? q.stars : 0;
  const prefix = stars ? '★'.repeat(stars) + '☆'.repeat(5 - stars) + ' ' : '';
  const o = document.createElement('option');
  o.value = s.code;
  o.textContent = `${prefix}${s.nom}${s.commune ? ' (' + s.commune + ')' : ''}`;
  og.appendChild(o);
});
```

**Tri** : dans chaque `<optgroup>`, les stations sont triées par score décroissant (les meilleures en tête), puis par nom alphabétique à score égal. Les stations sans quality data vont en fin de groupe.

### 6.2 Stat-card "Fiabilité" dans Exploration

**Emplacement** : dans `statsRow` (analyse.html:436), ajouter une **5e carte** en première position (avant Min/Max/Moyenne/Mesures).

**Contenu** :
```html
<div class="stat-card quality-card">
  <div class="s-label">Fiabilité</div>
  <div class="s-value">
    <span class="stars">★★★★☆</span>
    <span class="percent">82%</span>
  </div>
  <div class="quality-grade" style="color:#34A853">Grade A</div>
  <details class="quality-details">
    <summary>Détails</summary>
    <ul>
      <li>Volume : 3 240 mesures (90/100)</li>
      <li>Couverture : 25 / 32 paramètres (78/100)</li>
      <li>Récence : mesure < 6 mois (100/100)</li>
      <li>Régularité : 82 % de mois actifs (82/100)</li>
      <li>Historique : 18 ans (90/100)</li>
    </ul>
  </details>
</div>
```

**Mise à jour** : appelée dans `updateStats()` (analyse.html:846) à partir de `window.QUALITY.stations[code]`.

### 6.3 Refonte du classement onglet "Paramètres"

**Cible** : bloc `stationRanking` (analyse.html:497).

**Remplacement** : un tableau HTML trié par score composite décroissant.

```
┌──────┬──────────────────┬─────────────┬────────┬────────┬──────────┬────────────┬────────────┐
│ Rang │ Station          │ Note        │ Volume │ Params │ Récence  │ Régularité │ Historique │
├──────┼──────────────────┼─────────────┼────────┼────────┼──────────┼────────────┼────────────┤
│  1   │ Beauvais-Amont   │ ★★★★★ 92% 🟢│ 5 420  │ 28/32  │ <6 mois  │ 78 %       │ 18 ans     │
│  2   │ Creil-centre     │ ★★★★☆ 81% 🟢│ 3 240  │ 25/32  │ 1-2 ans  │ 62 %       │ 15 ans     │
└──────┴──────────────────┴─────────────┴────────┴────────┴──────────┴────────────┴────────────┘
```

**Fonctionnalités** :
- Colonnes triables (clic sur l'en-tête).
- Pastille couleur (🟢🟠🔴) devant la note.
- Champ de recherche par nom en haut.
- Responsive : sur mobile, seules les colonnes Rang/Station/Note sont visibles, les autres dans un `<details>`.

---

## 7. Cas limites

### 7.1 Script Python
- **Station sans mesures** → score 0, grade E, stars 0, color rouge. Pas de crash.
- **Station avec 1 seule mesure** → Volume < 10 → score composite plafonné à 19 (grade E). Évite qu'une station avec une seule mesure récente affiche 100 % de régularité.
- **Paramètres inconnus** (non listés dans `config.json` PARAM_INFO) → ignorés dans le critère Couverture.
- **Dates invalides/vides** → exclues du calcul récence/régularité.
- **`master_table.csv` manquant** → script échoue avec message explicite pointant vers l'étape pipeline manquante.

### 7.2 Dashboard
- **`station_quality.json` absent** → `console.warn('[quality] JSON non disponible — lancer scripts/08_export_station_quality.py')`. Les selects affichent les stations sans étoiles, la stat-card affiche `—`, le classement Paramètres conserve son comportement ancien (fallback sur nb de paramètres comptés depuis `DATA`).
- **Station présente dans `DATA` mais absente du JSON quality** → affichée sans étoiles, pas d'erreur.
- **Station présente dans le JSON quality mais plus dans `DATA`** → ignorée lors du rendu (pas d'entrée `<option>`).

---

## 8. Tests

### 8.1 Tests unitaires Python — `tests/test_station_quality.py`

- **Station riche** : 5 000 mesures, 30 params, dernière mesure < 6 mois, 15 ans d'historique → attendu grade A, score ≥ 85.
- **Station pauvre** : 5 mesures sur 1 mois en 2008 → attendu grade E, score ≤ 19 (règle de plafonnement).
- **Station vide** : 0 mesure → score 0, pas de crash.
- **Invariants** :
  - Somme des poids = 1.0 ± 1e-9
  - Tous les sous-scores ∈ [0, 100]
  - Score composite ∈ [0, 100]
  - `stars` ∈ {0, 1, 2, 3, 4, 5}, cohérent avec `grade`.
- **Paramètres inconnus** : une mesure pour un paramètre hors des 32 officiels n'incrémente pas le critère Couverture.

### 8.2 Tests manuels dashboard (non-régression)

- Avant/après fix `spanGaps` sur une station riche (ex. Nitrates à Beauvais-Amont) : vérifier que la ligne est continue.
- Avant/après sur une station pauvre : vérifier que les points restent visibles et que les zones grises (gaps ≥ 3 mois) sont bien dessinées.
- Ouverture de la page sans `station_quality.json` : vérifier que le dashboard fonctionne sans étoiles et sans erreur.
- Changement de station dans Exploration : vérifier que la stat-card Fiabilité se met à jour.
- Tri par colonne dans le tableau Paramètres : vérifier qu'il fonctionne et qu'il est stable.

---

## 9. Sécurité et impact

- **Actions destructrices** : aucune. Le nouveau script ne lit que `master_table.csv` / `config.json` et écrit uniquement `dashboard/station_quality.json` (fichier neuf).
- **Compatibilité** : dashboard reste fonctionnel si le JSON est absent (dégradation propre).
- **Performance** : calcul O(N mesures) une seule fois côté Python ; côté dashboard, lecture d'un JSON ~50 kB (200 stations) avec lookup O(1) par station.

---

## 10. Fichiers modifiés / créés

**Créés** :
- `scripts/08_export_station_quality.py`
- `dashboard/station_quality.json` (généré)
- `tests/test_station_quality.py`

**Modifiés** :
- `dashboard/analyse.html` (fix `spanGaps`, chargement JSON quality, populateSelect avec étoiles, updateStats avec stat-card Fiabilité, refonte stationRanking)
- `README.md` (nouvelle étape dans "Pipeline d'exécution")

---

## 11. Hors scope (volontairement non traité)

- Intégration du score dans `dashboard/public.html` (carte interactive) — prévu pour une itération ultérieure, le JSON est conçu pour être réutilisable.
- Export du score dans un rapport PDF/xlsx — non demandé.
- Notification automatique quand une station passe sous un seuil — non demandé.
