const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel,
  BorderStyle, WidthType, ShadingType, PageBreak, PageNumber,
  TableOfContents, TabStopType, TabStopPosition
} = require("docx");

// --- Couleurs ---
const BLEU_MARINE = "1B4F72";
const BLEU_CLAIR = "AED6F1";
const BLEU_HEADER = "D5E8F0";
const GRIS_CLAIR = "F2F3F4";
const BLANC = "FFFFFF";
const ORANGE = "E67E22";

// --- Helpers ---
const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };
const cellMargins = { top: 80, bottom: 80, left: 120, right: 120 };

function heading1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 400, after: 200 },
    children: [new TextRun({ text, bold: true, size: 32, font: "Arial", color: BLEU_MARINE })],
  });
}
function heading2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 300, after: 150 },
    children: [new TextRun({ text, bold: true, size: 28, font: "Arial", color: BLEU_MARINE })],
  });
}
function heading3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 200, after: 100 },
    children: [new TextRun({ text, bold: true, size: 24, font: "Arial", color: BLEU_MARINE })],
  });
}
function para(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120 },
    alignment: opts.align || AlignmentType.JUSTIFIED,
    children: [new TextRun({ text, size: 24, font: "Arial", ...opts })],
  });
}
function boldPara(label, text) {
  return new Paragraph({
    spacing: { after: 120 },
    alignment: AlignmentType.JUSTIFIED,
    children: [
      new TextRun({ text: label, bold: true, size: 24, font: "Arial" }),
      new TextRun({ text, size: 24, font: "Arial" }),
    ],
  });
}
function italicPara(text) {
  return new Paragraph({
    spacing: { after: 120 },
    alignment: AlignmentType.JUSTIFIED,
    children: [new TextRun({ text, size: 22, font: "Arial", italics: true, color: "555555" })],
  });
}
function codePara(text) {
  return new Paragraph({
    spacing: { after: 100 },
    children: [new TextRun({ text, size: 20, font: "Consolas", color: "2C3E50" })],
  });
}
function emptyLine() {
  return new Paragraph({ spacing: { after: 60 }, children: [] });
}
function bullet(text, boldLabel) {
  const children = [];
  if (boldLabel) {
    children.push(new TextRun({ text: boldLabel, bold: true, size: 24, font: "Arial" }));
  }
  children.push(new TextRun({ text, size: 24, font: "Arial" }));
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80 },
    children,
  });
}

function makeTableRow(cells, isHeader = false) {
  return new TableRow({
    children: cells.map((text, i) =>
      new TableCell({
        borders,
        margins: cellMargins,
        width: { size: Math.floor(9360 / cells.length), type: WidthType.DXA },
        shading: isHeader ? { fill: BLEU_CLAIR, type: ShadingType.CLEAR } : undefined,
        children: [new Paragraph({
          children: [new TextRun({ text: String(text), bold: isHeader, size: 22, font: "Arial" })],
        })],
      })
    ),
  });
}

function makeTable(headers, rows) {
  const colCount = headers.length;
  const colWidth = Math.floor(9360 / colCount);
  return new Table({
    width: { size: 9360, type: WidthType.DXA },
    columnWidths: Array(colCount).fill(colWidth),
    rows: [
      makeTableRow(headers, true),
      ...rows.map(r => makeTableRow(r)),
    ],
  });
}

// ===================================================================
// PAGE DE GARDE
// ===================================================================
const pageDeGarde = [
  emptyLine(), emptyLine(), emptyLine(), emptyLine(), emptyLine(),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 100 },
    children: [new TextRun({ text: "RAPPORT TECHNIQUE", size: 52, bold: true, font: "Arial", color: BLEU_MARINE })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 200 },
    children: [new TextRun({ text: "Systeme de Prediction de la Qualite de l'Eau", size: 40, font: "Arial", color: BLEU_MARINE })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 60 },
    children: [new TextRun({ text: "par Machine Learning Multi-Modeles", size: 40, font: "Arial", color: BLEU_MARINE })],
  }),
  emptyLine(), emptyLine(),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 200 },
    children: [new TextRun({ text: "Projet VisEauOise v6.0", size: 36, font: "Arial", color: "2E86C1" })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 400 },
    children: [new TextRun({ text: "Surveillance predictive des eaux de surface du bassin de l'Oise", size: 28, font: "Arial", color: "5DADE2" })],
  }),
  emptyLine(), emptyLine(), emptyLine(),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "MIR 2024-2025", size: 28, font: "Arial", bold: true })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "UniLaSalle Beauvais", size: 26, font: "Arial" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({ text: "Avril 2026", size: 24, font: "Arial", italics: true })] }),
  new Paragraph({ children: [new PageBreak()] }),
];

// TABLE DES MATIERES
const toc = [
  heading1("Table des matieres"),
  new TableOfContents("Table des matieres", { hyperlink: true, headingStyleRange: "1-3" }),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 1 — INTRODUCTION
// ===================================================================
const section1 = [
  heading1("1. Introduction et Contexte du Projet"),

  heading2("1.1 Problematique environnementale"),
  para("La qualite des eaux de surface constitue un enjeu environnemental et sanitaire majeur. En France, la Directive-Cadre sur l'Eau (DCE 2000/60/CE) impose aux Etats membres d'atteindre le bon etat ecologique et chimique de l'ensemble des masses d'eau. Le departement de l'Oise, avec son reseau hydrographique dense (Oise, Therain, Avelon, Breal, Nonette), fait l'objet d'une surveillance accrue en raison de la coexistence d'activites agricoles intensives (grandes cultures cerealieres, betteraves), de zones urbaines (Beauvais, Creil, Compiegne) et d'ecosystemes sensibles (zones humides, forets)."),
  para("Les methodes classiques de surveillance reposent sur des campagnes de prelevement ponctuelles (mensuelles ou trimestrielles) suivies d'analyses en laboratoire. Cette approche presente des limites : delai entre prelevement et alerte (5 a 15 jours), cout eleve des analyses (~150 euros par prelevement multi-parametres), couverture temporelle limitee, et surtout incapacite a anticiper les degradations futures."),

  heading2("1.2 Objectif du projet"),
  para("J'ai concu VisEauOise comme un systeme de surveillance predictive des eaux de surface dans un rayon de 40 km autour de Beauvais. L'objectif est de predire l'evolution de 32 parametres physico-chimiques sur un horizon de 1 a 6 mois, en exploitant conjointement 20 ans de donnees historiques (2006-2026), des donnees meteorologiques et un contexte geospatial (occupation des sols, geologie, pente)."),
  para("Le systeme compare automatiquement 4 a 5 modeles de Machine Learning et selectionne le plus performant par backtest walk-forward pour chaque couple station/parametre, sans intervention manuelle. Les predictions alimentent un dashboard HTML interactif permettant de visualiser et comparer les modeles."),

  heading2("1.3 Choix de la zone geographique"),
  para("J'ai centre la zone d'etude sur les coordonnees 49.4295 N, 2.0807 E (centre de Beauvais) avec un rayon de 40 km. Ce rayon a ete choisi pour englober le bassin versant du Therain et une partie significative du bassin de l'Oise, tout en restant dans un perimetre climatiquement homogene. La configuration est externalisee dans config.yaml :"),
  codePara("zone:"),
  codePara("  latitude: 49.4295"),
  codePara("  longitude: 2.0807"),
  codePara("  rayon_km: 40"),
  codePara("  departements: [\"60\"]"),
  para("Ce parametrage permet de modifier facilement la zone d'etude sans toucher au code — il suffit de changer les coordonnees et relancer le pipeline."),

  heading2("1.4 Les 32 parametres surveilles"),
  para("J'ai selectionne 32 parametres repartis en 4 familles, couvrant l'essentiel des indicateurs de qualite des eaux de surface reglementes par la DCE :"),
  makeTable(
    ["Famille", "Nombre", "Parametres", "Interet"],
    [
      ["Physico-chimiques", "11", "Nitrates, Orthophosphates, Ammonium, DBO5, DCO, Temperature, pH, Conductivite, O2 dissous, MES, Turbidite", "Indicateurs generaux de pollution organique et minerale"],
      ["Nutriments", "6", "Phosphore total, Azote Kjeldahl, Saturation O2, Carbone organique, Chlorures, Sulfates", "Marqueurs d'eutrophisation et charge organique"],
      ["Metaux lourds", "8", "Plomb, Cadmium, Cuivre, Zinc, Chrome, Nickel, Mercure, Arsenic", "Micropolluants toxiques (normes NQE-MA DCE)"],
      ["Pesticides", "7", "Atrazine, Glyphosate, Diuron, Metolachlore, AMPA, Isoproturon, Chlortoluron", "Residus phytosanitaires du nord de la France"],
    ]
  ),
  emptyLine(),
  para("Chaque parametre est identifie par son code Sandre (ex : 1340 = Nitrates). Le mapping code-label est centralise dans config.yaml, ce qui permet d'ajouter de nouveaux parametres sans modifier le code."),

  heading2("1.5 Architecture technique globale"),
  para("Le projet est organise en un pipeline de 7 scripts Python executes sequentiellement, un module de configuration partage, un moteur ML, et un dashboard HTML. L'architecture suit le principe de separation des responsabilites :"),
  bullet("config.yaml + config_loader.py : configuration centralisee unique", "Configuration : "),
  bullet("01 a 05 : acquisition et preparation des donnees (ETL)", "Pipeline ETL : "),
  bullet("06_predictions_ml.py : moteur d'entrainement multi-modeles", "ML : "),
  bullet("dashboard/ : 4 pages HTML statiques + Chart.js + Leaflet.js", "Visualisation : "),
  bullet("tests/ : 22 tests unitaires + integration (pytest)", "Tests : "),
  bullet(".github/workflows/ci.yml : CI avec ruff + pytest", "CI/CD : "),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 2 — ARCHITECTURE ET CONFIGURATION
// ===================================================================
const section2 = [
  heading1("2. Architecture Logicielle et Configuration Centralisee"),

  heading2("2.1 Probleme initial : les chemins et constantes en dur"),
  para("Au debut du developpement, chaque script contenait ses propres chemins en dur (ex : r\"C:\\VisEauOise\\data\\raw\\...\") et ses propres constantes (rayon de recherche, seuils, hyperparametres). Cette approche posait trois problemes : (1) toute modification necessitait de parcourir tous les fichiers, (2) le risque d'incoherence entre scripts etait eleve, (3) le code n'etait pas portable entre machines."),

  heading2("2.2 Solution : config.yaml"),
  para("J'ai cree un fichier YAML unique centralisant toute la configuration du projet : chemins des fichiers, URLs des API, parametres geographiques, temporels, meteorologiques, ML, et seuils de qualite. Le YAML a ete choisi plutot que JSON pour sa lisibilite (commentaires possibles, pas de virgules finales) et plutot qu'un .env car la structure est hierarchique."),
  para("Extrait de la section ML :"),
  codePara("ml:"),
  codePara("  version: \"6.0\""),
  codePara("  frequence: mensuelle"),
  codePara("  horizon_court: 3    # mois (predictions fiables)"),
  codePara("  horizon_long: 6     # mois (tendances indicatives)"),
  codePara("  backtest_folds: 3   # folds pour walk-forward"),
  codePara("  min_points_serie: 8 # minimum pour global"),
  codePara("  min_points_local: 18 # minimum pour Prophet/SARIMA"),
  codePara("  global_margin: 0.97  # marge de preference global"),
  emptyLine(),
  para("Justification des valeurs :"),
  bullet("horizon_court = 3 : au-dela de 3 mois, l'incertitude meteorologique augmente significativement. Les predictions a court terme (1-3 mois) sont les plus fiables."),
  bullet("horizon_long = 6 : permet de couvrir un semestre, utile pour les tendances saisonnieres, mais avec une incertitude croissante."),
  bullet("backtest_folds = 3 : compromis entre robustesse de l'evaluation et temps de calcul. Avec 20 ans de donnees mensuelles, 3 folds suffisent pour evaluer la stabilite."),
  bullet("min_points_serie = 8 : en-dessous de 8 points mensuels, il n'y a pas assez de donnees pour entrainer un modele fiable meme global."),
  bullet("min_points_local = 18 : Prophet et SARIMA necessitent au moins 18 mois pour capturer une saisonnalite annuelle. C'est un seuil recommande par la documentation Prophet."),
  bullet("global_margin = 0.97 : un modele local ne remplace le global que s'il bat sa MAE de plus de 3%. Cette marge favorise les modeles globaux qui exploitent la meteorologie, sauf quand le local est significativement meilleur."),

  heading2("2.3 config_loader.py : le module partage"),
  para("Le module config_loader.py (67 lignes) fournit 5 fonctions utilitaires importees par tous les scripts :"),
  makeTable(
    ["Fonction", "Role", "Detail technique"],
    [
      ["load_config()", "Charge config.yaml", "yaml.safe_load() pour la securite. Termine le programme si fichier absent."],
      ["resolve_path(relative)", "Resout un chemin relatif", "Retourne PROJECT_ROOT / relative. Cross-platform grace a pathlib."],
      ["get_params_cibles(cfg)", "Extrait les 32 parametres", "Dict {code_sandre: label}. Convertit les cles en str."],
      ["get_seuils(cfg)", "Retourne les seuils de qualite", "Fallback a {} si section absente."],
      ["setup_logging(cfg, name, log_file)", "Configure le logging unifie", "Console + fichier optionnel. Evite les doublons de handlers."],
    ]
  ),
  emptyLine(),
  para("Le choix de yaml.safe_load() plutot que yaml.load() est delibere : safe_load n'execute pas de code Python arbitraire present dans le YAML, ce qui previent les injections."),
  para("La constante PROJECT_ROOT = Path(__file__).resolve().parent.parent identifie la racine du projet a partir de l'emplacement du fichier config_loader.py (scripts/), en remontant d'un niveau. Tous les chemins sont ensuite resolus relativement a cette racine."),

  heading2("2.4 Seuils de qualite par parametre"),
  para("Chaque parametre dispose de 4 seuils definissant 5 classes de qualite : Excellente, Bonne, Moyenne, Mauvaise, Critique. Ces seuils sont alignes sur les normes DCE et les recommandations OMS. Exemples :"),
  makeTable(
    ["Parametre", "Excellente", "Bonne", "Moyenne", "Mauvaise", "Critique", "Logique"],
    [
      ["Nitrates (mg/L)", "< 10", "10-25", "25-50", "50-100", "> 100", "Croissant"],
      ["O2 dissous (mg/L)", "> 9", "7-9", "5-7", "3-5", "< 3", "Inverse"],
      ["pH", "7.0-8.0", "6.5-8.5", "6.0-9.0", "5.5-9.5", "Hors plage", "Plage"],
      ["Cadmium (ug/L)", "< 0.08", "0.08-0.15", "0.15-0.25", "0.25-1.5", "> 1.5", "Croissant"],
    ]
  ),
  emptyLine(),
  para("J'ai implemente trois logiques de seuils dans la fonction score_qualite() :"),
  bullet("Croissante (inv: false) : une valeur basse est favorable (nitrates, metaux). Les seuils sont compares de gauche a droite."),
  bullet("Inversee (inv: true) : une valeur elevee est favorable (oxygene dissous, saturation). Les seuils sont compares en sens inverse."),
  bullet("pH (inv: \"ph\") : logique de plage centree sur 7.0-8.0. L'ecart a la plage neutre determine la classe. C'est un cas particulier car ni croissant ni decroissant."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 3 — PIPELINE DE DONNEES
// ===================================================================
const section3 = [
  heading1("3. Pipeline d'Acquisition et Preparation des Donnees"),

  heading2("3.1 Vue d'ensemble du flux"),
  para("Le pipeline est compose de 7 scripts executes dans l'ordre suivant :"),
  codePara("API Hub'Eau  -->  01_stations.py  -->  stations.csv"),
  codePara("API Hub'Eau  -->  02_analyses.py  -->  analyses_brutes.csv (6.1M lignes)"),
  codePara("API ADES     -->  02_analyses.py  -->  ades.csv (complement nappes)"),
  codePara("API Open-Meteo -> 03_meteo.py     -->  meteo_stations.csv"),
  codePara("analyses_brutes -> 05_compress.py  -->  analyses_slim.csv (2.4M lignes)"),
  codePara("slim + meteo  -->  04_master.py    -->  master_table.csv (30 250 lignes)"),
  codePara("master_table  -->  06_ml.py        -->  predictions.json (4 MB)"),
  emptyLine(),
  para("Chaque script est autonome, resumable, et produit un fichier intermediaire identifie. Si un script echoue a mi-parcours, il reprend exactement la ou il s'etait arrete grace a des fichiers de progression."),

  heading2("3.2 Acquisition des stations (01_recuperer_stations.py)"),
  para("Ce script interroge l'API Hub'Eau v2 pour recuperer les stations de mesure. L'appel API utilise les coordonnees et le rayon configures dans config.yaml :"),
  codePara("GET https://hubeau.eaufrance.fr/api/v2/qualite_rivieres/station_pc"),
  codePara("  ?latitude=49.4295&longitude=2.0807&distance=40&size=1000&format=json"),
  para("J'extrais 9 colonnes utiles (code_station, libelle_station, coordonnees, commune, departement, cours d'eau, dates d'ouverture/fermeture). Le filtrage des colonnes est defensif : seules les colonnes presentes dans la reponse API sont selectionnees, ce qui evite les erreurs si l'API change de schema."),
  para("Le fichier de sortie utilise l'encodage UTF-8 avec BOM (utf-8-sig) pour garantir l'affichage correct des accents dans Excel."),

  heading2("3.3 Acquisition des analyses (02_recuperer_analyses.py)"),
  heading3("3.3.1 Strategie d'acquisition"),
  para("C'est le script le plus complexe du pipeline d'acquisition. Il telecharge 20 ans d'analyses pour 32 parametres sur le departement 60, soit potentiellement 32 x 20 = 640 combinaisons parametre/annee. Chaque combinaison genere une requete paginee a l'API Hub'Eau."),
  para("Le volume total est consequent : environ 6.1 millions de lignes brutes, representant ~17 Go de donnees non compressees."),

  heading3("3.3.2 Mecanisme de reprise (resume)"),
  para("Pour gerer les interruptions (timeout, deconnexion, rate limiting), j'ai implemente un systeme de reprise base sur un fichier de progression progression_analyses.csv. Chaque triplet (departement, code_parametre, annee) traite avec succes est enregistre. Au redemarrage, le script charge la progression existante et saute les combinaisons deja traitees."),
  codePara("def charger_progression():"),
  codePara("    # Lit le CSV de progression"),
  codePara("    # Retourne un set de tuples (dept, code_param, annee)"),
  codePara("    # En cas de corruption -> supprime et recommence"),
  para("J'ai ajoute une protection contre la corruption : si le fichier de progression a un schema invalide (par exemple apres une interruption pendant l'ecriture), il est supprime et le telechargement recommence entierement. C'est plus sur que de tenter de reparer un fichier corrompu."),

  heading3("3.3.3 Gestion du rate limiting"),
  para("L'API Hub'Eau impose des limites de debit. Mon approche :"),
  bullet("0.2 secondes entre chaque page d'une meme requete (sleep inter-page)"),
  bullet("0.3 secondes entre deux combinaisons differentes"),
  bullet("En cas de HTTP 429 (Too Many Requests) : pause de 30 secondes puis retry"),
  bullet("Codes 200 et 206 (OK / Partial Content) : donnees valides"),
  bullet("Code 204 (No Content) : pas de donnees pour cette combinaison, passe a la suivante"),

  heading3("3.3.4 Ecriture incrementale"),
  para("Choix technique important : j'ecris les donnees en mode append (ajout) au fichier CSV plutot que de tout stocker en memoire. Avec 6.1 millions de lignes, charger l'ensemble en RAM serait problematique (>4 Go de memoire). L'ecriture incrementale (header uniquement sur le premier chunk) permet de traiter des volumes illimites avec une empreinte memoire constante."),

  heading3("3.3.5 Complement ADES (nappes souterraines)"),
  para("En complement des eaux de surface, je telecharge 4 parametres depuis l'API ADES (nappes souterraines) pour le departement 60 :"),
  makeTable(
    ["Code Sandre", "Parametre", "Interet"],
    [
      ["1340", "Nitrates nappe", "Correlation avec nitrates de surface"],
      ["1107", "Glyphosate nappe", "Persistance dans les nappes"],
      ["1263", "Diuron nappe", "Interdit depuis 2008, encore detecte"],
      ["1108", "AMPA nappe", "Metabolite du glyphosate"],
    ]
  ),

  heading2("3.4 Enrichissement meteorologique (03_recuperer_meteo.py)"),
  heading3("3.4.1 Source : Open-Meteo Archive API"),
  para("L'API Open-Meteo fournit des donnees meteorologiques journalieres historiques. Pour chaque zone geographique, je telecharge 4 variables : precipitation_sum, temperature_2m_max, temperature_2m_min, temperature_2m_mean."),

  heading3("3.4.2 Optimisation par zones geographiques"),
  para("Plutot que de telecharger la meteo pour chacune des 200+ stations (ce qui genererait des centaines de requetes quasi-identiques pour des stations proches), j'ai implemente un systeme de regroupement par zones. Les coordonnees sont arrondies a 2 decimales (config : zone_decimals: 2), ce qui correspond a une resolution d'environ 1-2 km. Les stations situees dans la meme zone partagent les memes donnees meteo."),
  codePara("# Exemple : deux stations proches"),
  codePara("# Station A : lat=49.4312, lon=2.0845 -> zone (49.43, 2.08)"),
  codePara("# Station B : lat=49.4298, lon=2.0891 -> zone (49.43, 2.09)"),
  para("Cette optimisation reduit le nombre de requetes de ~200 a ~30-50 zones uniques."),

  heading3("3.4.3 Pre-remplissage de 45 jours"),
  para("Les features hydro-meteorologiques utilisent des fenetres glissantes (jusqu'a 30 jours). Si la premiere observation d'une station date du 15 janvier 2010, il faut disposer de la meteo depuis le 1er decembre 2009. J'ajoute donc automatiquement 45 jours de pre-remplissage (configurable : pre_rolling_days: 45) avant la premiere observation pour garantir la validite de toutes les fenetres glissantes."),

  heading3("3.4.4 Les 17 features hydro-meteorologiques"),
  para("A partir des 4 variables brutes, je calcule 17 features derivees dans la fonction ajouter_features_hydro() :"),
  makeTable(
    ["Feature", "Calcul", "Interet pour la qualite de l'eau"],
    [
      ["amplitude_thermique_c", "temp_max - temp_min", "Stress thermique journalier"],
      ["jour_pluvieux", "precipitation >= 1mm", "Flag binaire, utilise dans les cumuls"],
      ["pluie_cumul_3j/7j/14j/30j", "Somme glissante", "Ruissellement et lessivage des sols"],
      ["pluie_jours_7j/30j", "Comptage jours pluvieux", "Persistance de la pluie (vs. orage unique)"],
      ["pluie_intensite_7j", "cumul_7j / jours_7j", "Distingue pluie fine de pluie violente"],
      ["temp_moy_7j / temp_moy_30j", "Moyenne glissante", "Tendance thermique"],
      ["amplitude_thermique_7j", "Moyenne amplitude sur 7j", "Variabilite climatique"],
      ["pluie_temp_ratio_30j", "cumul_30j / (temp_30j + 1)", "Indice hydro-thermique"],
      ["jours_secs_consecutifs", "Compteur (remis a 0 si pluie)", "Secheresse = concentration polluants"],
    ]
  ),
  emptyLine(),
  para("Le compteur de jours secs consecutifs merite une explication : c'est un compteur qui s'incremente chaque jour sans pluie et se remet a zero des qu'il pleut. J'ai implemente cela avec une boucle rather qu'un shift/diff car cela preserv correctement la remise a zero."),

  heading2("3.5 Compression des analyses (05_compresser_analyses_v2.py)"),
  para("Les analyses brutes (6.1 millions de lignes, ~17 Go) sont trop volumineuses pour etre manipulees directement. Ce script les compresse en 3 etapes :"),
  bullet("Lecture en chunks : taille configurable (chunk_size: 100000 dans config.yaml). Chaque chunk est traite independamment, ce qui maintient une empreinte memoire constante."),
  bullet("Selection des colonnes utiles : 11 colonnes sur les ~30 du fichier brut. Les colonnes manquantes sont ajoutees avec pd.NA."),
  bullet("Validation et nettoyage : conversion numerique du resultat (drop si NaN), coercion des dates (drop si invalide), nettoyage des codes stations."),
  para("Resultat : de 6.1 millions a 2.4 millions de lignes, soit un taux de compression de 60%. Le fichier passe de ~17 Go a ~287 Mo."),

  heading2("3.6 Construction de la table maitre (04_construire_master.py)"),
  heading3("3.6.1 Les 7 etapes de construction"),
  para("La table maitre (master_table.csv) est le coeur du systeme. Elle integre toutes les sources en une seule table analytique :"),
  bullet("Chargement des 3 sources : stations.csv, meteo_stations.csv, analyses_slim.csv", "Etape 1 : "),
  bullet("Nettoyage et deduplication : codes normalises, dates validees, resultats numeriques. Deduplication par mediane sur le triplet (station, date, parametre).", "Etape 2 : "),
  bullet("Enrichissement des metadonnees : merge des coordonnees, commune, departement, cours d'eau depuis stations.csv.", "Etape 3 : "),
  bullet("Comblement des lacunes : les communes/departements manquants sont remplis par reference croisee avec le fichier slim.", "Etape 4 : "),
  bullet("Jointure meteorologique en 2 passes : d'abord correspondance exacte (station + date), puis correspondance au plus proche geographiquement pour les stations sans meteo directe.", "Etape 5 : "),
  bullet("Features temporelles : annee, mois, trimestre, saison (Hiver=12,1,2 / Printemps=3,4,5 / Ete=6,7,8 / Automne=9,10,11).", "Etape 6 : "),
  bullet("Sauvegarde du fichier final : master_table.csv (~8.7 Mo, ~30 250 lignes, ~50 colonnes).", "Etape 7 : "),

  heading3("3.6.2 Strategie de jointure meteo"),
  para("La jointure meteo en 2 passes est une decision technique importante. La premiere passe fait une jointure exacte sur (code_station, date) — c'est le cas ideal quand la meteo de la station est disponible. La deuxieme passe gere les stations sans correspondance : j'utilise un algorithme de plus proche voisin geographique base sur la distance euclidienne :"),
  codePara("distance = sqrt((lat_analyse - lat_meteo)^2 + (lon_analyse - lon_meteo)^2)"),
  para("J'ai choisi la distance euclidienne plutot que la formule de Haversine car a l'echelle d'un departement (~100 km), la courbure terrestre est negligeable et le calcul est beaucoup plus rapide."),

  heading3("3.6.3 Choix de la mediane comme agregation"),
  para("Quand plusieurs mesures existent pour le meme triplet (station, date, parametre), j'utilise la mediane plutot que la moyenne. La mediane est plus robuste aux valeurs aberrantes (outliers) qui sont frequentes dans les donnees environnementales (erreurs de mesure, contaminations ponctuelles)."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 4 — FEATURE ENGINEERING
// ===================================================================
const section4 = [
  heading1("4. Feature Engineering pour le Machine Learning"),

  heading2("4.1 Aggregation mensuelle"),
  para("Les donnees brutes sont a frequence irreguliere (prelevements ponctuels). Pour le ML, j'ai choisi une aggregation mensuelle car :"),
  bullet("La frequence typique des prelevements est mensuelle ou trimestrielle — une granularite plus fine genererait trop de donnees manquantes."),
  bullet("Les processus physico-chimiques (eutrophisation, lessivage, dilution) operent a l'echelle de semaines a mois."),
  bullet("L'horizon de prediction (1-6 mois) correspond a cette echelle temporelle."),
  para("L'aggregation mensuelle de la meteo utilise des agregations adaptees a chaque variable :"),
  makeTable(
    ["Variable meteo", "Agregation mensuelle", "Justification"],
    [
      ["precipitation_mm", "Somme", "Volume total de pluie dans le mois"],
      ["jour_pluvieux", "Somme", "Nombre de jours de pluie dans le mois"],
      ["temp_moy_c", "Moyenne", "Temperature representatif du mois"],
      ["temp_max_c", "Max", "Temperature extreme atteinte"],
      ["temp_min_c", "Min", "Temperature minimale atteinte"],
      ["pluie_cumul_30j", "Max", "Pic de cumul atteint dans le mois"],
      ["jours_secs_consecutifs", "Dernier (last)", "Etat de secheresse en fin de mois"],
    ]
  ),

  heading2("4.2 Imputation des valeurs manquantes"),
  para("Les series temporelles environnementales comportent inevitablement des lacunes (mois sans prelevement). J'ai implemente une strategie d'imputation en 4 niveaux dans la fonction add_monthly_target_fill() :"),
  bullet("Interpolation lineaire (limit=2, les deux directions) : pour les trous de 1-2 mois, on estime la valeur par interpolation entre les mesures encadrantes."),
  bullet("Moyenne climatologique mensuelle : pour les trous plus longs, j'utilise la moyenne historique du mois concerne pour cette station. Par exemple, si les nitrates manquent en mars 2020, j'utilise la moyenne des nitrates en mars sur toutes les annees disponibles."),
  bullet("Mediane globale : en dernier recours, la mediane de toute la serie. Ce cas est rare."),
  para("Important : j'ai cree deux colonnes distinctes : resultat_obs (valeur originale, NaN si absente) et resultat_model (valeur imputee, jamais NaN). Le ML s'entraine sur resultat_model mais l'evaluation (backtest) ne se fait que sur les mois ou resultat_obs est disponible. Cela evite d'evaluer les performances sur des valeurs imputees."),

  heading2("4.3 Features temporelles"),
  para("Le temps est encode de plusieurs manieres complementaires pour capturer differents aspects :"),
  makeTable(
    ["Feature", "Formule", "Ce qu'elle capture"],
    [
      ["mois (1-12)", "date.month", "Saisonnalite categorique"],
      ["sin_mois", "sin(2*pi*mois/12)", "Saisonnalite continue (composante sinus)"],
      ["cos_mois", "cos(2*pi*mois/12)", "Saisonnalite continue (composante cosinus)"],
      ["annee", "date.year", "Tendance interannuelle"],
      ["trimestre (1-4)", "date.quarter", "Regroupement saisonnier"],
      ["trend (0 a N)", "Index croissant", "Tendance lineaire globale"],
      ["months_since_obs", "Mois depuis derniere mesure", "Fraicheur de l'information"],
    ]
  ),
  emptyLine(),
  para("L'encodage sin/cos du mois est crucial : il evite la discontinuite entre decembre (12) et janvier (1). Avec un encodage lineaire du mois, le modele verrait decembre et janvier comme tres distants (12 vs 1). Avec sin/cos, ils sont proches sur le cercle trigonometrique, ce qui correspond a la realite physique (continuite climatique)."),

  heading2("4.4 Features de lags et rolling"),
  para("Les lags capturent l'autocorrelation temporelle — la valeur d'un parametre depend de ses valeurs passees. J'ai selectionne 5 lags :"),
  makeTable(
    ["Feature", "Calcul", "Justification"],
    [
      ["lag1, lag2, lag3", "Valeur a t-1, t-2, t-3 mois", "Inertie a court terme (mois precedents)"],
      ["lag6", "Valeur a t-6 mois", "Cycle semestriel"],
      ["lag12", "Valeur a t-12 mois", "Cycle annuel (meme mois, annee precedente)"],
      ["roll3, roll6, roll12", "Moyenne glissante sur 3/6/12 mois", "Tendance lissee a differentes echelles"],
      ["std3, std6", "Ecart-type glissant sur 3/6 mois", "Volatilite recente"],
      ["delta_1m", "valeur(t) - valeur(t-1)", "Taux de variation mensuel"],
      ["seasonal_gap", "valeur(t) - valeur(t-12)", "Ecart au meme mois l'annee precedente"],
    ]
  ),
  emptyLine(),
  para("Le lag12 et le seasonal_gap sont particulierement importants pour les parametres a forte saisonnalite (nitrates eleves en hiver car lessivage des engrais, oxygene dissous bas en ete car eau chaude dissout moins d'O2). Ils permettent au modele d'apprendre le cycle annuel."),

  heading2("4.5 Features meteo derivees mensuelles"),
  para("En plus des 17 features hydro-meteorologiques journalieres, je calcule 6 features meteo supplementaires a l'echelle mensuelle :"),
  bullet("precip_3m_sum_mm / precip_6m_sum_mm : cumuls de precipitation sur 3 et 6 mois. Capturent l'historique pluviometrique recent."),
  bullet("pluie_jours_3m : nombre de jours pluvieux sur 3 mois. Utile pour distinguer des periodes seches prolongees."),
  bullet("temp_3m_mean_c / temp_6m_mean_c : moyennes de temperature sur 3 et 6 mois. Capturent la tendance thermique."),
  bullet("precip_anomalie_pct : deviation de la precipitation par rapport a la climatologie mensuelle, en pourcentage. Identifie les mois anormalement secs ou humides."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 5 — LES 5 MODELES ML
// ===================================================================
const section5 = [
  heading1("5. Les Modeles de Machine Learning"),
  para("Le moteur de predictions v6.0 utilise une architecture d'ensemble combinant 3 modeles globaux (entraines sur toutes les stations simultanement) et 2 modeles locaux (entraines par station/parametre). Cette dichotomie est un choix delibere."),

  heading2("5.1 Modeles globaux vs locaux : pourquoi les deux ?"),
  para("Les modeles globaux voient l'ensemble des stations et exploitent les features tabulaires (meteo, lags, SIG). Leur force est la generalisation : meme pour une station avec peu de donnees, ils beneficient des patterns appris sur les 143 autres stations. En revanche, ils ne capturent pas finement la dynamique propre a chaque station."),
  para("Les modeles locaux sont entraines specifiquement pour chaque couple station/parametre. Ils capturent la saisonnalite et la tendance propres a cette serie, mais ne beneficient pas des features exogenes (meteo) et necessitent un historique suffisant."),
  para("La combinaison des deux approches, avec selection automatique par MAE, tire le meilleur de chaque monde."),

  // --- LightGBM ---
  heading2("5.2 LightGBM (Light Gradient Boosting Machine)"),
  heading3("5.2.1 Principe algorithmique"),
  para("LightGBM est un algorithme de gradient boosting developpe par Microsoft Research en 2017. Il construit sequentiellement des arbres de decision faibles, chaque arbre corrigeant les erreurs du precedent. Sa specificite est la strategie de croissance leaf-wise (par feuille) : plutot que de developper tous les noeuds d'un meme niveau, il choisit la feuille qui reduit le plus la perte. Cela donne des arbres desequilibres mais plus precis."),
  para("Deux optimisations le distinguent : GOSS (Gradient-based One-Side Sampling) qui sous-echantillonne les observations a faible gradient, et EFB (Exclusive Feature Bundling) qui regroupe les features mutuellement exclusives pour reduire la dimensionnalite."),

  heading3("5.2.2 Hyperparametres choisis"),
  codePara("LGBMRegressor("),
  codePara("    learning_rate=0.03,      # Pas d'apprentissage"),
  codePara("    n_estimators=300,         # Nombre d'arbres"),
  codePara("    num_leaves=31,            # Feuilles par arbre"),
  codePara("    min_child_samples=10,     # Min observations par feuille"),
  codePara("    subsample=0.9,            # 90% des lignes par arbre"),
  codePara("    colsample_bytree=0.9,     # 90% des features par arbre"),
  codePara("    random_state=42,          # Reproductibilite"),
  codePara("    verbose=-1,               # Pas de sortie console"),
  codePara(")"),
  emptyLine(),
  para("Justification detaillee :"),
  bullet("learning_rate = 0.03 : un taux faible (la valeur par defaut est 0.1) ralentit l'apprentissage mais ameliore la generalisation. Combine avec 300 arbres, cela donne un budget d'apprentissage total de 0.03 x 300 = 9, suffisant pour converger sans surapprentissage.", "learning_rate : "),
  bullet("num_leaves = 31 : la valeur par defaut de LightGBM. Chaque arbre peut avoir jusqu'a 31 feuilles terminales, ce qui permet de capturer des interactions complexes tout en restant interpretable. En leaf-wise, 31 feuilles correspondent a des arbres de profondeur ~5.", "num_leaves : "),
  bullet("min_child_samples = 10 : chaque feuille doit contenir au moins 10 observations. Cette contrainte regularise le modele et evite les feuilles trop specifiques (overfitting).", "min_child_samples : "),
  bullet("subsample = 0.9, colsample_bytree = 0.9 : 10% de donnees et de features sont exclus aleatoirement a chaque arbre (stochastic gradient boosting). Cela diversifie les arbres et reduit le surapprentissage, similaire au principe du Random Forest.", "subsample, colsample : "),
  para("La difference entre le regresseur (300 arbres) et le classifieur (250 arbres) est deliberee : la classification binaire (depassement oui/non) converge plus vite que la regression continue car le probleme est plus simple."),

  heading3("5.2.3 Avantage cle : gestion native des NaN"),
  para("LightGBM gere nativement les valeurs manquantes sans imputation. A chaque noeud de decision, l'algorithme apprend la meilleure direction (gauche ou droite) pour les NaN. C'est un avantage majeur pour nos donnees environnementales ou les lacunes sont frequentes (features SIG partiellement disponibles, meteo manquante)."),

  // --- XGBoost ---
  heading2("5.3 XGBoost (eXtreme Gradient Boosting)"),
  heading3("5.3.1 Principe algorithmique"),
  para("XGBoost, developpe par Tianqi Chen en 2016, est l'algorithme de reference en gradient boosting. Contrairement a LightGBM, il utilise une strategie de croissance level-wise (par niveau) : a chaque iteration, tous les noeuds d'un meme niveau sont developpes simultanement, produisant des arbres equilibres. La fonction objectif inclut explicitement un terme de regularisation L1 (Lasso) et L2 (Ridge) sur les poids des feuilles."),

  heading3("5.3.2 Hyperparametres choisis"),
  codePara("XGBRegressor("),
  codePara("    learning_rate=0.03,"),
  codePara("    n_estimators=300,"),
  codePara("    max_depth=6,             # Profondeur max par arbre"),
  codePara("    min_child_weight=5,      # Poids min par feuille"),
  codePara("    subsample=0.9,"),
  codePara("    colsample_bytree=0.9,"),
  codePara("    tree_method=\"hist\",      # Construction par histogrammes"),
  codePara("    random_state=42,"),
  codePara("    verbosity=0,"),
  codePara(")"),
  emptyLine(),
  para("Comparaison avec LightGBM :"),
  bullet("max_depth = 6 au lieu de num_leaves = 31 : XGBoost controle la complexite par la profondeur, LightGBM par le nombre de feuilles. Profondeur 6 correspond a 2^6 = 64 feuilles maximales, mais en pratique les arbres sont elagues, donnant ~20-40 feuilles.", "max_depth : "),
  bullet("min_child_weight = 5 : equivalent de min_child_samples mais base sur la somme des Hessians (derivees secondes). Plus robuste theoriquement, mais similaire en pratique avec nos donnees.", "min_child_weight : "),
  bullet("tree_method = \"hist\" : utilise des histogrammes pour accelerer la recherche des points de coupure (split points). Similaire a la technique native de LightGBM, ~3x plus rapide que l'approche exacte.", "tree_method : "),
  bullet("Le classifieur ajoute eval_metric = \"logloss\" : log-loss est la metrique standard pour la classification binaire, plus discriminante que l'accuracy.", "eval_metric : "),

  // --- Random Forest ---
  heading2("5.4 Random Forest"),
  heading3("5.4.1 Principe algorithmique"),
  para("Random Forest (Breiman, 2001) construit un ensemble de N arbres de decision independants. Chaque arbre est entraine sur un echantillon bootstrap (tirage avec remise) du dataset, avec un sous-ensemble aleatoire de features a chaque noeud. La prediction finale est la moyenne des predictions. Cette double randomisation (lignes + colonnes) diversifie les arbres et reduit la variance du modele."),
  para("J'utilise Random Forest comme baseline : si ni LightGBM ni XGBoost ne le battent sur un parametre donne, c'est le signe que les donnees ne beneficient pas du boosting (possible surapprentissage ou donnees trop bruitees)."),

  heading3("5.4.2 Hyperparametres choisis"),
  codePara("RandomForestRegressor("),
  codePara("    n_estimators=300,       # Nombre d'arbres"),
  codePara("    max_depth=10,           # Profondeur limitee"),
  codePara("    min_samples_leaf=3,     # Min observations par feuille"),
  codePara("    random_state=42,"),
  codePara("    n_jobs=-1,              # Parallelisation (tous les coeurs)"),
  codePara(")"),
  emptyLine(),
  bullet("n_estimators = 300 : meme nombre que les modeles de boosting pour une comparaison equitable.", "n_estimators : "),
  bullet("max_depth = 10 : plus limite que XGBoost (6) car RF n'a pas de regularisation explicite. Limiter la profondeur est le principal moyen d'eviter le surapprentissage.", "max_depth : "),
  bullet("Le classifieur ajoute class_weight = \"balanced\" : reponderation automatique des classes inversement proportionnelle a leur frequence. Crucial car les depassements de seuils (classe positive) sont rares (~5-15% des cas).", "class_weight : "),
  bullet("n_jobs = -1 : parallelisation sur tous les coeurs CPU disponibles. Contrairement au boosting (sequentiel), RF peut etre parallelise car les arbres sont independants.", "n_jobs : "),

  // --- Prophet ---
  heading2("5.5 Prophet (Meta)"),
  heading3("5.5.1 Principe algorithmique"),
  para("Prophet, developpe par Meta en 2017, decompose une serie temporelle en trois composantes additives : tendance (lineaire ou logistique avec points de changement), saisonnalite (series de Fourier), et bruit. L'estimation est bayesienne via Stan (MCMC ou MAP), fournissant nativement des intervalles de confiance."),
  para("Son avantage principal est sa robustesse aux donnees manquantes et irregulieres — exactement le profil de nos donnees de prelevements."),

  heading3("5.5.2 Configuration detaillee"),
  codePara("Prophet("),
  codePara("    yearly_seasonality=True,   # Saisonnalite annuelle"),
  codePara("    weekly_seasonality=False,   # Pas de cycle hebdo"),
  codePara("    daily_seasonality=False,    # Pas de cycle journalier"),
  codePara("    interval_width=0.8,         # Intervalle de confiance 80%"),
  codePara("    n_changepoints=min(8, len(df)//3),  # Points de rupture"),
  codePara("    changepoint_prior_scale=0.05,  # Flexibilite tendance"),
  codePara(")"),
  emptyLine(),
  bullet("yearly_seasonality = True : les parametres de qualite de l'eau ont une forte saisonnalite annuelle (nitrates eleves en hiver, oxygene bas en ete). Prophet modele cela par des series de Fourier a periode 12 mois.", "Saisonnalite : "),
  bullet("weekly/daily = False : nos donnees sont mensuelles, pas de sens de chercher des cycles intra-mensuels.", "Desactivation : "),
  bullet("interval_width = 0.8 : bande de confiance a 80% (10% de risque de chaque cote). Choix pragmatique : 95% serait trop large pour etre informatif.", "Confiance : "),
  bullet("n_changepoints = min(8, len(df)//3) : nombre de points ou la tendance peut changer de pente. Adaptatif a la longueur de la serie (1 point de rupture pour 3 mois de donnees, max 8). Trop de changepoints = surapprentissage de la tendance.", "Changepoints : "),
  bullet("changepoint_prior_scale = 0.05 : regularisation bayesienne de la flexibilite de la tendance. Valeur faible (defaut = 0.05) = tendance lisse. Augmenter a 0.5 donnerait une tendance tres flexible qui s'adapterait a chaque fluctuation.", "Prior scale : "),

  heading3("5.5.3 Minimum 18 points"),
  para("J'impose un minimum de 18 observations mensuelles (min_points_local: 18). Ce seuil vient de la necessite de couvrir au moins 1.5 cycle annuel pour estimer correctement les coefficients de Fourier saisonniers. Avec moins de 12 mois, Prophet ne peut pas estimer un cycle complet."),

  // --- SARIMA ---
  heading2("5.6 SARIMA (Seasonal ARIMA)"),
  heading3("5.6.1 Principe algorithmique"),
  para("SARIMA (Box-Jenkins, 1976) combine un modele ARIMA(p,d,q) pour la tendance et un composant saisonnier (P,D,Q,s) pour les motifs periodiques. L'estimation est faite par maximum de vraisemblance. C'est le modele statistique de reference pour les series temporelles saisonnieres."),
  para("J'inclus SARIMA comme benchmark rigoureux : si un modele de ML ne bat pas SARIMA, c'est que le ML n'apporte pas de valeur ajoutee pour ce parametre (la dynamique est purement auto-regressive)."),

  heading3("5.6.2 Selection adaptative de l'ordre"),
  para("Plutot qu'une specification fixe, j'adapte l'ordre SARIMA a la longueur de la serie :"),
  makeTable(
    ["Longueur serie", "Specification", "Raison"],
    [
      [">= 24 mois", "ARIMA(1,1,1) x (1,0,1,12)", "Saisonnalite annuelle complete (2+ cycles)"],
      ["12-23 mois", "ARIMA(1,1,1) x (0,0,0,0)", "Pas assez pour estimer la composante saisonniere"],
      ["< 12 mois", "ARMA(1,0,1) x (0,0,0,0)", "Pas de differenciation (serie trop courte)"],
    ]
  ),
  emptyLine(),
  para("Les parametres (1,1,1) signifient : 1 terme auto-regressif (la valeur depend de la precedente), 1 differenciation (on modelise les variations plutot que les niveaux), 1 terme de moyenne mobile (le bruit depend du bruit precedent). C'est la specification la plus parcimonieuse qui capture les deux dynamiques principales."),

  heading3("5.6.3 Limites observees"),
  para("En pratique, SARIMA n'a pas ete selectionne comme meilleur modele sur les resultats v6.0. Cela s'explique par : (1) l'hypothese de linearite est trop restrictive pour les interactions meteo/qualite, (2) les series sont souvent trop irregulieres pour une estimation stable, (3) le modele ne beneficie pas des features exogenes. Neanmoins, sa presence force les modeles ML a demontrer une valeur ajoutee reelle."),

  heading2("5.7 Tableau recapitulatif"),
  makeTable(
    ["Modele", "Type", "Scope", "Points forts", "Selections v6.0"],
    [
      ["LightGBM", "Boosting", "Global", "Rapide, NaN natifs, meteo+SIG", "246"],
      ["XGBoost", "Boosting", "Global", "Regularisation L1/L2, stable", "203"],
      ["RandomForest", "Bagging", "Global", "Robuste, baseline fiable", "479"],
      ["Prophet", "Bayesien", "Local", "Saisonnalite, intervalles", "191"],
      ["SARIMA", "Statistique", "Local", "Benchmark theorique", "0"],
    ]
  ),
  emptyLine(),
  para("Le resultat surprenant est la dominance de Random Forest (479 selections, soit 43%). Cela indique que pour de nombreux couples station/parametre, un modele simple et robuste suffit, et que le boosting ne se justifie que quand les features meteo apportent un gain significatif. C'est un resultat important qui valide le choix d'inclure RF comme baseline."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 6 — BACKTEST ET SELECTION
// ===================================================================
const section6 = [
  heading1("6. Backtest Walk-Forward et Selection de Modele"),

  heading2("6.1 Pourquoi le walk-forward ?"),
  para("En series temporelles, la validation croisee classique (k-fold) est inappropriee car elle melange passe et futur : un fold de validation peut contenir des donnees anterieures au fold d'entrainement, violant la causalite temporelle. Le modele apprendrait alors a 'predire le passe' plutot que le futur."),
  para("Le walk-forward (ou time-series split) respecte la chronologie : l'entrainement utilise uniquement les donnees anterieures a la date de validation. J'utilise 3 folds temporels (backtest_folds: 3) :"),
  codePara("Fold 1:  Train [debut ............ t1]  Valid [t1]"),
  codePara("Fold 2:  Train [debut ................ t2]  Valid [t2]"),
  codePara("Fold 3:  Train [debut ..................... t3]  Valid [t3]"),
  para("A chaque fold, la fenetre d'entrainement s'agrandit (expanding window). Les dates de coupure (cutoffs) sont les derniers mois de donnees observees, selectionnes en espaçant suffisamment pour eviter le chevauchement."),

  heading2("6.2 Metriques d'evaluation"),
  heading3("6.2.1 MAE (Mean Absolute Error)"),
  para("J'ai choisi la MAE comme metrique principale plutot que le RMSE (Root Mean Squared Error) ou le R2. La MAE a l'avantage d'etre dans la meme unite que la variable predite (mg/L, degres, etc.), ce qui la rend directement interpretable. De plus, elle est moins sensible aux outliers que le RMSE (qui penalise les grandes erreurs au carre)."),
  codePara("MAE = (1/n) * somme(|reel_i - predit_i|)"),

  heading3("6.2.2 Score de confiance"),
  para("Le ratio MAE/moyenne de la variable donne un score de confiance normalise :"),
  makeTable(
    ["Ratio MAE/moyenne", "Niveau de confiance", "Interpretation"],
    [
      ["< 10%", "Haute", "Le modele predit a moins de 10% d'erreur relative"],
      ["10-25%", "Moyenne", "Predictions utiles mais incertaines"],
      ["> 25%", "Faible", "Tendances indicatives uniquement"],
    ]
  ),
  emptyLine(),
  codePara("def confiance_from_mae(mae, ymoy):"),
  codePara("    ratio = mae / (abs(ymoy) + 1e-9)  # +epsilon evite div par 0"),
  codePara("    if ratio < 0.10: return \"haute\""),
  codePara("    if ratio < 0.25: return \"moyenne\""),
  codePara("    return \"faible\""),

  heading2("6.3 Intervalles de confiance par quantiles"),
  para("Pour chaque prediction, je fournis un intervalle de confiance [borne_basse, borne_haute]. Plutot qu'un intervalle parametrique (hypothese gaussienne), j'utilise les quantiles q10 et q90 des residus de backtest :"),
  codePara("residu = valeur_reelle - valeur_predite"),
  codePara("q10 = np.percentile(residus, 10)  # borne basse"),
  codePara("q90 = np.percentile(residus, 90)  # borne haute"),
  codePara("prediction_basse = prediction + q10"),
  codePara("prediction_haute = prediction + q90"),
  para("Cette approche est distribution-free : elle ne suppose pas que les erreurs sont normales (ce qui est rarement le cas en environnement). L'intervalle contient 80% des erreurs historiques de backtest."),

  heading2("6.4 Marge de preference globale (GLOBAL_MARGIN)"),
  para("Le parametre GLOBAL_MARGIN = 0.97 introduit un biais delibere en faveur des modeles globaux. Un modele local (Prophet, SARIMA) ne remplace le global que s'il bat sa MAE de plus de 3% :"),
  codePara("if nom_modele in ('Prophet', 'SARIMA'):"),
  codePara("    if score < meilleur_score * GLOBAL_MARGIN:  # 0.97"),
  codePara("        meilleur = nom_modele  # Local selectionne"),
  para("Justification : les modeles globaux exploitent la meteorologie et le contexte SIG, informations non accessibles aux modeles locaux. A MAE egale, le global est preferable car il capture des mecanismes causaux (impact de la pluie sur les nitrates) plutot que des correlations statistiques (autocorrelation temporelle). La marge de 3% est un compromis empirique : suffisamment faible pour ne pas bloquer un local vraiment meilleur, suffisamment elevee pour eviter les selections par bruit."),

  heading2("6.5 Classificateur de depassement"),
  para("En plus de la regression (predire la valeur), j'entraine un classificateur binaire pour estimer la probabilite de depassement des seuils reglementaires (classes Mauvaise/Critique). Le classifieur utilise les memes features et le meme backtest que le regresseur, mais avec une cible binaire : 1 si depassement, 0 sinon."),
  para("La probabilite de depassement est estimee par predict_proba(), qui retourne un score entre 0 et 1. Un seuil de 0.5 est utilise pour la decision : si P(depassement) >= 0.5, une alerte est emise."),
  para("Difficulte : les depassements sont rares (~5-15% des cas). Pour gerer ce desequilibre de classes, le Random Forest utilise class_weight='balanced' et le seuil minimal d'entrainement est de 2 classes distinctes (pas de classifieur si 100% des observations sont dans la meme classe)."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 7 — ENTRAINEMENT GLOBAL DETAILLE
// ===================================================================
const section7 = [
  heading1("7. Entrainement des Modeles Globaux : Detail du Code"),

  heading2("7.1 Structure du panel multi-stations"),
  para("Les modeles globaux sont entraines sur un panel regroupant toutes les stations pour un parametre donne. La fonction build_monthly_panel() construit ce panel :"),
  bullet("Pour chaque station ayant au moins min_points_serie (8) observations du parametre."),
  bullet("On genere un index mensuel complet (date_range du premier au dernier mois observe)."),
  bullet("Les mois sans observation sont remplis par imputation (section 4.2)."),
  bullet("Les features temporelles, lags, rolling, et meteo sont calculees."),
  para("Le panel resultant contient typiquement 10 000 a 16 000 lignes (ex : Nitrates = 15 995 lignes mensuelles pour 141 stations)."),

  heading2("7.2 Fonction train_single_global_model()"),
  para("Cette fonction entraine un modele global unique (ex: LightGBM) sur le panel complet. Pour chaque horizon h de 1 a HORIZON_LONG (6) :"),
  bullet("Creation de la variable cible : shift de resultat_obs de -h mois (on predit h mois dans le futur)."),
  bullet("Filtrage : ne garde que les lignes ou la cible ET l'observation sont disponibles (is_observed=1). Minimum 20 lignes requises."),
  bullet("Ajout des dummies stations : encodage one-hot des codes stations. Cela permet au modele d'apprendre des intercepts differents par station."),
  bullet("Backtest walk-forward sur 3 folds (voir section 6.1)."),
  bullet("Entrainement du modele final sur TOUTE la donnee (pas juste le dernier fold)."),
  bullet("Calcul des quantiles de residus (q10, q90) pour les intervalles de confiance."),

  heading2("7.3 Fonction predict_global()"),
  para("Pour generer les predictions d'une station donnee, predict_global() :"),
  bullet("Prend la derniere ligne observee de la station (latest_row) avec toutes ses features."),
  bullet("Pour chaque horizon h (1 a 6 mois) :"),
  bullet("  - Encode les features + dummy station"),
  bullet("  - Regression : reg.predict(X) → valeur predite (clippee a >= 0)"),
  bullet("  - Classification : clf.predict_proba(X)[:, 1] → probabilite de depassement"),
  bullet("  - Date de prediction : date_derniere_obs + h mois"),
  bullet("  - Horizon : 'court' si h <= 3, 'long' si h > 3"),
  bullet("  - Bornes : prediction + q10/q90 des residus"),
  para("Le clipping a 0 est important : les concentrations physico-chimiques ne peuvent pas etre negatives, mais le modele peut predire des valeurs negatives en cas de forte baisse prevue."),

  heading2("7.4 Boucle principale : train_all_global_models()"),
  para("Cette fonction itere sur tous les modeles disponibles dans le registre GLOBAL_MODELS :"),
  codePara("GLOBAL_MODELS = {}"),
  codePara("if USE_LGB:"),
  codePara("    GLOBAL_MODELS['LightGBM'] = {'reg': make_lgb_reg, 'clf': make_lgb_clf}"),
  codePara("if USE_XGB:"),
  codePara("    GLOBAL_MODELS['XGBoost'] = {'reg': make_xgb_reg, 'clf': make_xgb_clf}"),
  codePara("GLOBAL_MODELS['RandomForest'] = {'reg': make_rf_reg, 'clf': make_rf_clf}"),
  para("Les imports de LightGBM et XGBoost sont conditionnels (try/except ImportError). Si une librairie n'est pas installee, le modele est simplement desactive. RandomForest est toujours disponible car il vient de scikit-learn (dependance core)."),
  para("Le registre utilise des factories (fonctions qui creent les modeles) plutot que des instances, car chaque horizon necessite un modele vierge."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 8 — DASHBOARD
// ===================================================================
const section8 = [
  heading1("8. Dashboard de Visualisation"),

  heading2("8.1 Architecture front-end"),
  para("Le dashboard est compose de 4 pages HTML statiques servies par un simple serveur HTTP (python -m http.server). Aucun framework front-end n'est utilise — c'est du HTML/CSS/JS vanilla avec des librairies CDN :"),
  makeTable(
    ["Librairie", "Version", "Usage"],
    [
      ["Chart.js", "4.4.1", "Graphiques (lignes, barres, scatter)"],
      ["chartjs-adapter-date-fns", "3.0.0", "Axe temporel proportionnel"],
      ["PapaParse", "5.4.1", "Parsing CSV cote client"],
      ["Leaflet.js", "1.9.4", "Carte interactive"],
      ["jsPDF", "2.5.1", "Export PDF"],
      ["html2canvas", "1.4.1", "Capture d'ecran des graphiques"],
    ]
  ),

  heading2("8.2 Module Predictions : comparaison multi-modeles"),
  para("L'onglet Predictions est le coeur du dashboard. Il affiche :"),
  bullet("Un bandeau de confiance : niveau de confiance, meilleur modele, incertitude, meteo utilisee ou non."),
  bullet("Des pills cliquables pour chaque modele : toggle on/off, couleur distincte, MAE affichee, etoile pour le meilleur."),
  bullet("Un graphique a axe temporel proportionnel (type: 'time') superposant l'historique et les predictions de tous les modeles actives."),
  bullet("Un graphique de comparaison MAE en barres."),
  bullet("Un tableau de performances detaillees avec classement."),

  heading3("8.2.1 Axe temporel proportionnel"),
  para("Un probleme courant dans les graphiques de series temporelles est l'axe X categorique (chaque point equidistant). Avec 24 mois d'historique et 6 mois de prediction, les 6 mois occupent autant de place que les 24 mois, deformant la perception. J'ai resolu cela en utilisant un axe type: 'time' de Chart.js avec l'adaptateur date-fns, ou chaque mois est positionne proportionnellement sur l'axe."),

  heading3("8.2.2 Continuite des courbes"),
  para("Pour eviter le gap visuel entre historique et predictions, chaque courbe de prediction demarre au dernier point historique (point de jonction). Cela donne une continuite visuelle naturelle."),

  heading3("8.2.3 Normalisation des noms de modeles"),
  para("Les predictions.json v5.0 utilisaient des noms comme 'GlobalLightGBM', 'ProphetLocal'. La v6.0 utilise 'LightGBM', 'Prophet'. J'ai ajoute un mapping de normalisation au chargement pour assurer la compatibilite :"),
  codePara("const NAME_MAP = {"),
  codePara("  GlobalLightGBM: 'LightGBM',"),
  codePara("  GlobalXGBoost: 'XGBoost',"),
  codePara("  ProphetLocal: 'Prophet',"),
  codePara("  SARIMALocal: 'SARIMA'"),
  codePara("};"),

  heading2("8.3 Station par defaut intelligente"),
  para("Plutot que de selectionner la premiere station alphabetiquement (qui peut avoir des donnees anciennes), le dashboard detecte automatiquement la station avec les predictions les plus recentes et la pre-selectionne dans l'onglet Predictions."),

  heading2("8.4 Export PDF"),
  para("Le dashboard permet d'exporter un rapport PDF de la station selectionnee via jsPDF + html2canvas. Le PDF inclut l'en-tete, les statistiques, le bandeau de confiance, et les graphiques rendus en image."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 9 — TESTS ET CI
// ===================================================================
const section9 = [
  heading1("9. Tests Automatises et Integration Continue"),

  heading2("9.1 Structure des tests"),
  para("Le projet comporte 22 tests unitaires repartis en 3 fichiers :"),
  makeTable(
    ["Fichier", "Tests", "Couverture"],
    [
      ["test_config.py", "9", "Chargement config, sections requises, chemins, parametres, seuils, ML, zone, API"],
      ["test_qualite.py", "13", "Scoring de qualite pour chaque logique (croissant, inverse, pH), cas limites"],
      ["test_predictions_schema.py", "10", "Schema du JSON de sortie, meta, stations, predictions, MAE, confiance"],
    ]
  ),
  emptyLine(),
  para("Les tests de config verifient que le config.yaml est valide et complet : 32 parametres, seuils pour chaque parametre, valeurs ML coherentes (horizon_court=3, backtest_folds=3, etc.)."),
  para("Les tests de qualite verifient le scoring pour les 3 logiques : Nitrates (croissant, < 10 = Excellente), O2 dissous (inverse, > 9 = Excellente), pH (plage, 7-8 = Excellente). Les cas limites (valeurs aux seuils exacts, NaN, None) sont testes."),
  para("Les tests de predictions verifient que le fichier predictions.json genere respecte le schema attendu : version 6.0, au moins 2 modeles, structure station/param/predictions correcte."),

  heading2("9.2 Integration continue (GitHub Actions)"),
  para("Le fichier .github/workflows/ci.yml execute automatiquement a chaque push ou pull request :"),
  bullet("Lint avec ruff : verification des erreurs de syntaxe (E), import (F), et warnings (W), en ignorant E501 (longueur de ligne) pour pragmatisme."),
  bullet("Tests avec pytest : execution de test_config.py et test_qualite.py (les tests de predictions sont conditionnes a l'existence du fichier)."),
  bullet("Validation du config.yaml : chargement avec yaml.safe_load pour verifier la syntaxe."),
  bullet("Verification des main guards : tous les scripts doivent avoir if __name__ == '__main__' pour etre importables sans execution."),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 10 — RESULTATS
// ===================================================================
const section10 = [
  heading1("10. Resultats et Analyse"),

  heading2("10.1 Resultats globaux v6.0"),
  para("Le run v6.0 du 9 avril 2026 a produit les resultats suivants sur 57 stations et 32 parametres, soit 1 119 combinaisons station/parametre avec predictions :"),
  makeTable(
    ["Metrique", "Valeur"],
    [
      ["Total predictions generees", "6 174"],
      ["Predictions 2025-2026", "4 928 (80%)"],
      ["Stations avec predictions", "57"],
      ["Parametres couverts", "32"],
      ["Taille predictions.json", "~4 MB"],
      ["Temps d'execution", "~32 minutes"],
    ]
  ),

  heading2("10.2 Repartition des modeles selectionnes"),
  makeTable(
    ["Modele", "Selections", "Pourcentage", "Analyse"],
    [
      ["RandomForest", "479", "43%", "Dominant — robustesse sur donnees bruitees"],
      ["LightGBM", "246", "22%", "Efficace quand la meteo est discriminante"],
      ["XGBoost", "203", "18%", "Regularisation utile sur certains parametres"],
      ["Prophet", "191", "17%", "Selectionne pour les series a forte saisonnalite"],
      ["SARIMA", "0", "0%", "Non selectionne (series trop irregulieres)"],
    ]
  ),
  emptyLine(),
  para("La dominance de Random Forest est un resultat empirique important. Il suggere que pour la majorite des couples station/parametre, un modele simple mais robuste est preferable a un modele complexe. Le boosting (LightGBM + XGBoost = 40%) est pertinent quand les features meteorologiques apportent une information discriminante."),
  para("L'absence de SARIMA confirme les limites du modele statistique classique face a des series irregulieres et heterogenes. Neanmoins, sa presence dans le benchmark a force les autres modeles a demontrer un gain reel."),

  heading2("10.3 Niveaux de confiance"),
  makeTable(
    ["Niveau", "Nombre", "Pourcentage", "Interpretation"],
    [
      ["Haute", "328", "29%", "MAE/moyenne < 10% — predictions fiables"],
      ["Moyenne", "249", "22%", "10-25% — predictions utiles avec prudence"],
      ["Faible", "503", "45%", "25%+ — tendances indicatives uniquement"],
      ["Aucune", "39", "4%", "Donnees insuffisantes"],
    ]
  ),
  emptyLine(),
  para("29% de confiance haute est un resultat encourageant pour un systeme automatise sans calibration manuelle. Les 45% de confiance faible concernent principalement les metaux lourds et pesticides dont les series sont courtes et irregulieres."),

  heading2("10.4 Analyse par famille de parametres"),
  para("Les performances varient selon la famille de parametres :"),
  bullet("Les physico-chimiques classiques (Nitrates, O2, Temperature, pH) ont les meilleures performances (60-80% de confiance haute/moyenne). Ce sont les parametres avec le plus de donnees historiques et la saisonnalite la plus marquee.", "Physico-chimiques : "),
  bullet("Les nutriments (Phosphore, Azote Kjeldahl) ont des performances intermediaires, liees a la variabilite des apports agricoles.", "Nutriments : "),
  bullet("Les metaux lourds ont des performances faibles en raison de series courtes et de concentrations souvent proches du seuil de detection.", "Metaux lourds : "),
  bullet("Les pesticides sont les plus difficiles a predire : concentrations tres faibles, detections episodiques, forte dependance aux pratiques agricoles locales.", "Pesticides : "),

  heading2("10.5 Limites identifiees"),
  bullet("Horizon au-dela de 3 mois : l'incertitude augmente significativement. Les predictions a 4-6 mois doivent etre traitees comme des tendances.", "Horizon : "),
  bullet("Evenements extremes : crues, pollutions accidentelles, canicules exceptionnelles ne sont pas dans l'historique d'entrainement.", "Extremes : "),
  bullet("SIG partiel : l'enrichissement geospatial necessite ArcGIS Pro et n'est pas disponible pour toutes les stations.", "SIG : "),
  bullet("Frequence mensuelle : les degradations rapides (quelques jours) ne sont pas capturees a cette granularite.", "Frequence : "),
  new Paragraph({ children: [new PageBreak()] }),
];

// ===================================================================
// SECTION 11 — CONCLUSION
// ===================================================================
const section11 = [
  heading1("11. Conclusion et Perspectives"),

  heading2("11.1 Bilan technique"),
  para("Le projet VisEauOise demontre la faisabilite d'un systeme de prediction de la qualite des eaux par Machine Learning multi-modeles, applique au bassin de l'Oise. En combinant 20 ans de donnees gouvernementales, 17 features hydro-meteorologiques et un contexte geospatial, le systeme produit des predictions mensuelles sur un horizon de 1 a 6 mois pour 32 parametres physico-chimiques."),
  para("L'architecture multi-modeles avec selection automatique par backtest walk-forward garantit la meilleure prediction pour chaque couple station/parametre. Le pipeline complet — de l'acquisition API a la visualisation dashboard — est entierement automatise, resumable, et configurable sans modification du code."),

  heading2("11.2 Competences mobilisees"),
  bullet("Ingenierie de donnees : acquisition API paginee, gestion de volumes (6M+ lignes), ETL, resume/reprise, compression"),
  bullet("Machine Learning : ensemble methods (boosting, bagging), cross-validation temporelle (walk-forward), feature engineering (lags, rolling, sin/cos), classification desequilibree"),
  bullet("Statistiques : SARIMA, decomposition de series temporelles, intervalles de confiance non-parametriques"),
  bullet("Geomatique : SIG, teledetection (Sentinel-2), MNT (Copernicus), geologie (BRGM WFS)"),
  bullet("Developpement web : HTML5, CSS3, JavaScript, Chart.js, Leaflet.js, responsive design"),
  bullet("DevOps : Git, GitHub Actions CI, tests automatises (pytest), linting (ruff), configuration YAML centralisee"),

  heading2("11.3 Perspectives d'evolution"),
  bullet("Integration de donnees temps reel (IoT, capteurs connectes) pour des predictions infra-mensuelles."),
  bullet("Exploration de modeles Deep Learning (LSTM, Transformers) pour les parametres avec historique suffisant (>100 mois)."),
  bullet("Ajout de features satellitaires : NDVI (vegetation), turbidite Sentinel-2, temperature de surface Landsat."),
  bullet("Deploiement cloud avec scheduler mensuel automatise (Docker + cron ou Airflow)."),
  bullet("Systeme d'alerte automatique par email ou webhook quand une prediction depasse un seuil critique."),
  para("Ce projet constitue une base solide pour un deploiement operationnel au service des collectivites, agences de l'eau et gestionnaires de milieux aquatiques du territoire de l'Oise."),
];

// ===================================================================
// ASSEMBLAGE DU DOCUMENT
// ===================================================================
const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: BLEU_MARINE },
        paragraph: { spacing: { before: 400, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: "Arial", color: BLEU_MARINE },
        paragraph: { spacing: { before: 300, after: 150 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: "Arial", color: BLEU_MARINE },
        paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: BLEU_MARINE, space: 4 } },
          children: [
            new TextRun({ text: "VisEauOise - Rapport Technique v6.0", italics: true, size: 18, font: "Arial", color: "808080" }),
          ],
        })],
      }),
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          border: { top: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC", space: 4 } },
          children: [
            new TextRun({ text: "Page ", size: 18, font: "Arial", color: "808080" }),
            new TextRun({ children: [PageNumber.CURRENT], size: 18, font: "Arial", color: "808080" }),
          ],
        })],
      }),
    },
    children: [
      ...pageDeGarde,
      ...toc,
      ...section1,
      ...section2,
      ...section3,
      ...section4,
      ...section5,
      ...section6,
      ...section7,
      ...section8,
      ...section9,
      ...section10,
      ...section11,
    ],
  }],
});

// --- Generation ---
Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("C:\\VisEauOise\\docs\\rapport_technique_VisEauOise.docx", buffer);
  console.log("Rapport genere : docs/rapport_technique_VisEauOise.docx");
  console.log("Taille : " + (buffer.length / 1024).toFixed(0) + " Ko");
  console.log("Sections : 11 chapitres");
});
