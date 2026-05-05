const pptxgen = require("pptxgenjs");
const fs = require("fs");

let pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "VisEauOise - UniLaSalle Beauvais";
pres.title = "Prediction de la Qualite de l'Eau par Machine Learning";

// --- PALETTE "Eau & Science" ---
const FOND_SOMBRE = "0A2342";
const FOND_CLAIR = "F4F9FF";
const ACCENT1 = "0077B6";
const ACCENT2 = "00B4D8";
const TEXTE_SOMBRE = "03045E";
const TEXTE_CLAIR = "FFFFFF";
const GRIS = "8B95A5";
const GRIS_CLAIR = "E8EDF2";

// Factory pour shadow (eviter mutation)
const mkShadow = () => ({ type: "outer", blur: 6, offset: 2, angle: 135, color: "000000", opacity: 0.12 });

// =====================================================================
// SLIDE 1 — Titre
// =====================================================================
let s1 = pres.addSlide();
s1.background = { color: FOND_SOMBRE };
// Bande decorative en haut
s1.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.08, fill: { color: ACCENT2 } });
// Vague stylisee
s1.addShape(pres.shapes.OVAL, { x: -2, y: 3.8, w: 14, h: 4, fill: { color: ACCENT1, transparency: 85 } });
s1.addShape(pres.shapes.OVAL, { x: -1, y: 4.2, w: 12, h: 3.5, fill: { color: ACCENT2, transparency: 90 } });

s1.addText("Prediction de la Qualite\nde l'Eau par Machine Learning", {
  x: 0.8, y: 0.8, w: 8.4, h: 2.4, fontSize: 38, fontFace: "Georgia",
  color: TEXTE_CLAIR, bold: true, lineSpacingMultiple: 1.2,
});
s1.addText("Projet VisEauOise", {
  x: 0.8, y: 3.0, w: 5, h: 0.6, fontSize: 22, fontFace: "Calibri",
  color: ACCENT2, bold: true,
});
s1.addText("Soutenance MIR 2024-2025  |  UniLaSalle Beauvais  |  Avril 2026", {
  x: 0.8, y: 3.6, w: 7, h: 0.5, fontSize: 14, fontFace: "Calibri", color: GRIS,
});
// Icone eau unicode
s1.addText([{ text: "\u{1F4A7}", options: { fontSize: 48 } }], {
  x: 8.5, y: 1.2, w: 1.2, h: 1.2, align: "center", valign: "middle",
});
s1.addNotes("Bonjour a tous. Je vais vous presenter le projet VisEauOise, un systeme de prediction de la qualite des eaux de surface par Machine Learning, developpe dans le cadre du MIR 2024-2025.");

// =====================================================================
// SLIDE 2 — Sommaire
// =====================================================================
let s2 = pres.addSlide();
s2.background = { color: FOND_CLAIR };
s2.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.08, h: 5.625, fill: { color: ACCENT1 } });

s2.addText("Sommaire", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 36, fontFace: "Georgia",
  color: TEXTE_SOMBRE, bold: true, margin: 0,
});

const sommaire = [
  { num: "01", titre: "Contexte & Enjeux", desc: "Pourquoi surveiller la qualite de l'eau ?" },
  { num: "02", titre: "Donnees & Pipeline", desc: "20 ans de mesures, 32 parametres, 200 stations" },
  { num: "03", titre: "Modeles de Machine Learning", desc: "5 modeles, selection automatique par backtest" },
  { num: "04", titre: "Resultats & Performances", desc: "Comparaison, confiance, predictions" },
  { num: "05", titre: "Conclusions & Perspectives", desc: "Apports, limites et prochaines etapes" },
];
sommaire.forEach((item, i) => {
  const yBase = 1.3 + i * 0.8;
  s2.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: yBase, w: 8.5, h: 0.65, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s2.addText(item.num, { x: 0.8, y: yBase, w: 0.7, h: 0.65, fontSize: 20, fontFace: "Georgia", color: ACCENT1, bold: true, valign: "middle" });
  s2.addText(item.titre, { x: 1.6, y: yBase, w: 3.5, h: 0.65, fontSize: 16, fontFace: "Calibri", color: TEXTE_SOMBRE, bold: true, valign: "middle" });
  s2.addText(item.desc, { x: 5.2, y: yBase, w: 3.8, h: 0.65, fontSize: 13, fontFace: "Calibri", color: GRIS, valign: "middle" });
});
s2.addNotes("Voici le plan de ma presentation en 5 parties : contexte, donnees, modeles ML, resultats, et conclusion.");

// =====================================================================
// SLIDE 3 — Contexte & Statistiques
// =====================================================================
let s3 = pres.addSlide();
s3.background = { color: FOND_CLAIR };
s3.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s3.addText("Contexte : Un enjeu mondial", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 32, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});
// Grande stat callout
s3.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.3, w: 4.2, h: 2.5, fill: { color: ACCENT1 }, shadow: mkShadow() });
s3.addText("2,2 Mds", {
  x: 0.6, y: 1.5, w: 4.2, h: 1.2, fontSize: 52, fontFace: "Georgia", color: TEXTE_CLAIR, bold: true, align: "center", valign: "middle",
});
s3.addText("de personnes sans acces\na une eau potable sure", {
  x: 0.6, y: 2.6, w: 4.2, h: 0.8, fontSize: 15, fontFace: "Calibri", color: TEXTE_CLAIR, align: "center", valign: "top",
});
s3.addText("Source : OMS / UNICEF, 2023", {
  x: 0.6, y: 3.4, w: 4.2, h: 0.35, fontSize: 10, fontFace: "Calibri", color: "90CAF9", align: "center", italic: true,
});
// Colonne droite
const stats3 = [
  { val: "DCE 2000", label: "Directive-Cadre sur l'Eau (Union Europeenne)" },
  { val: "5 classes", label: "Excellente > Bonne > Moyenne > Mauvaise > Critique" },
  { val: "32 params", label: "Physico-chimiques, metaux lourds, pesticides" },
];
stats3.forEach((st, i) => {
  const yy = 1.3 + i * 0.85;
  s3.addShape(pres.shapes.RECTANGLE, { x: 5.2, y: yy, w: 4.4, h: 0.7, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s3.addText(st.val, { x: 5.4, y: yy, w: 1.5, h: 0.7, fontSize: 16, fontFace: "Georgia", color: ACCENT1, bold: true, valign: "middle" });
  s3.addText(st.label, { x: 7.0, y: yy, w: 2.5, h: 0.7, fontSize: 12, fontFace: "Calibri", color: TEXTE_SOMBRE, valign: "middle" });
});
// Bas de slide
s3.addText("Le projet VisEauOise propose une surveillance predictive des eaux de surface autour de Beauvais (40 km) en exploitant 20 ans de donnees historiques.", {
  x: 0.6, y: 4.3, w: 9, h: 0.8, fontSize: 13, fontFace: "Calibri", color: GRIS, italic: true,
});
s3.addNotes("2,2 milliards de personnes n'ont pas acces a une eau potable sure. En Europe, la DCE impose le bon etat ecologique. VisEauOise repond a ce besoin avec du ML predictif.");

// =====================================================================
// SLIDE 4 — Parametres surveilles
// =====================================================================
let s4 = pres.addSlide();
s4.background = { color: FOND_CLAIR };
s4.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s4.addText("32 parametres de qualite surveilles", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

const familles = [
  { nom: "Physico-chimiques", count: "11", exemples: "Nitrates, pH, O2 dissous, Temperature, MES, Turbidite", color: "0077B6" },
  { nom: "Nutriments", count: "6", exemples: "Phosphore total, Azote Kjeldahl, Chlorures, Sulfates", color: "0096C7" },
  { nom: "Metaux lourds", count: "8", exemples: "Plomb, Cadmium, Cuivre, Zinc, Chrome, Nickel, Mercure", color: "00B4D8" },
  { nom: "Pesticides", count: "7", exemples: "Glyphosate, AMPA, Atrazine, Diuron, Metolachlore", color: "48CAE4" },
];
familles.forEach((f, i) => {
  const col = i % 2;
  const row = Math.floor(i / 2);
  const xx = 0.6 + col * 4.6;
  const yy = 1.2 + row * 1.9;
  s4.addShape(pres.shapes.RECTANGLE, { x: xx, y: yy, w: 4.2, h: 1.65, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s4.addShape(pres.shapes.RECTANGLE, { x: xx, y: yy, w: 0.08, h: 1.65, fill: { color: f.color } });
  s4.addText(f.count, { x: xx + 0.3, y: yy + 0.1, w: 0.8, h: 0.6, fontSize: 28, fontFace: "Georgia", color: f.color, bold: true, valign: "middle" });
  s4.addText(f.nom, { x: xx + 1.1, y: yy + 0.1, w: 2.8, h: 0.6, fontSize: 16, fontFace: "Calibri", color: TEXTE_SOMBRE, bold: true, valign: "middle" });
  s4.addText(f.exemples, { x: xx + 0.3, y: yy + 0.75, w: 3.6, h: 0.7, fontSize: 12, fontFace: "Calibri", color: GRIS });
});
s4.addNotes("Nous surveillons 32 parametres repartis en 4 familles, couvrant les principaux indicateurs de pollution organique, metallique et phytosanitaire.");

// =====================================================================
// SLIDE 5 — Le Dataset
// =====================================================================
let s5 = pres.addSlide();
s5.background = { color: FOND_CLAIR };
s5.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s5.addText("Les donnees : 20 ans de mesures", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});
// Stats en gros
const statsData = [
  { val: "200+", label: "Stations", icon: "\u{1F4CD}" },
  { val: "6.1M", label: "Mesures brutes", icon: "\u{1F4CA}" },
  { val: "20 ans", label: "2006 - 2026", icon: "\u{1F4C5}" },
  { val: "4 APIs", label: "Sources ouvertes", icon: "\u{1F310}" },
];
statsData.forEach((st, i) => {
  const xx = 0.5 + i * 2.35;
  s5.addShape(pres.shapes.RECTANGLE, { x: xx, y: 1.2, w: 2.1, h: 1.5, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s5.addText(st.icon, { x: xx, y: 1.25, w: 2.1, h: 0.5, fontSize: 24, align: "center", valign: "middle" });
  s5.addText(st.val, { x: xx, y: 1.7, w: 2.1, h: 0.5, fontSize: 26, fontFace: "Georgia", color: ACCENT1, bold: true, align: "center", valign: "middle" });
  s5.addText(st.label, { x: xx, y: 2.2, w: 2.1, h: 0.35, fontSize: 12, fontFace: "Calibri", color: GRIS, align: "center" });
});
// Tableau sources
s5.addTable([
  [
    { text: "Source", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Contenu", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Volume", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
  ],
  [{ text: "Hub'Eau NAIADES", options: { fontSize: 11 } }, { text: "Analyses physico-chimiques", options: { fontSize: 11 } }, { text: "6.1M lignes", options: { fontSize: 11 } }],
  [{ text: "ADES", options: { fontSize: 11 } }, { text: "Eaux souterraines (nappes)", options: { fontSize: 11 } }, { text: "Complement", options: { fontSize: 11 } }],
  [{ text: "Open-Meteo", options: { fontSize: 11 } }, { text: "Precipitation, temperature", options: { fontSize: 11 } }, { text: "100 Mo/station", options: { fontSize: 11 } }],
  [{ text: "Copernicus / BRGM", options: { fontSize: 11 } }, { text: "Occupation sols, geologie, MNT", options: { fontSize: 11 } }, { text: "SIG 500m", options: { fontSize: 11 } }],
], {
  x: 0.6, y: 3.0, w: 8.8, h: 2.0,
  border: { pt: 0.5, color: GRIS_CLAIR },
  colW: [2.5, 3.8, 2.5],
});
s5.addNotes("Le dataset combine 4 sources de donnees ouvertes. Hub'Eau fournit le gros des mesures, Open-Meteo les donnees climatiques, et Copernicus le contexte geospatial.");

// =====================================================================
// SLIDE 6 — Pipeline
// =====================================================================
let s6 = pres.addSlide();
s6.background = { color: FOND_CLAIR };
s6.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s6.addText("Pipeline ML : Vue d'ensemble", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

const steps = [
  { label: "Acquisition\nAPIs", color: "023E8A" },
  { label: "Nettoyage\nCompression", color: "0077B6" },
  { label: "Enrichissement\nMeteo + SIG", color: "0096C7" },
  { label: "Construction\nMaster Table", color: "00B4D8" },
  { label: "Entrainement\n5 Modeles ML", color: "48CAE4" },
  { label: "Predictions\nJSON + Dashboard", color: "90E0EF" },
];
steps.forEach((step, i) => {
  const xx = 0.3 + i * 1.6;
  s6.addShape(pres.shapes.RECTANGLE, { x: xx, y: 1.4, w: 1.4, h: 1.6, fill: { color: step.color }, shadow: mkShadow() });
  s6.addText(step.label, { x: xx, y: 1.4, w: 1.4, h: 1.6, fontSize: 11, fontFace: "Calibri", color: TEXTE_CLAIR, bold: true, align: "center", valign: "middle" });
  if (i < steps.length - 1) {
    s6.addText("\u25B6", { x: xx + 1.4, y: 1.9, w: 0.2, h: 0.5, fontSize: 16, color: GRIS, align: "center", valign: "middle" });
  }
});

// Details techniques
const details = [
  "9 scripts Python sequentiels, chacun resumable en cas d'interruption",
  "Configuration centralisee (config.yaml) + module partage (config_loader.py)",
  "Tests automatises (pytest) + Integration Continue (GitHub Actions)",
  "50+ colonnes dans le master table : meteo, SIG, temporel, mesures",
];
details.forEach((d, i) => {
  s6.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 3.4 + i * 0.5, w: 0.06, h: 0.35, fill: { color: ACCENT1 } });
  s6.addText(d, { x: 0.9, y: 3.4 + i * 0.5, w: 8.5, h: 0.35, fontSize: 12, fontFace: "Calibri", color: TEXTE_SOMBRE, valign: "middle" });
});
s6.addNotes("Le pipeline comporte 9 scripts Python. Chaque etape est autonome et resumable. La configuration est centralisee. Des tests et une CI garantissent la qualite.");

// =====================================================================
// SLIDE 7 — Preprocessing
// =====================================================================
let s7 = pres.addSlide();
s7.background = { color: FOND_CLAIR };
s7.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s7.addText("Preprocessing & Feature Engineering", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

// Colonne gauche
s7.addText("Nettoyage des donnees", { x: 0.6, y: 1.1, w: 4.2, h: 0.4, fontSize: 16, fontFace: "Calibri", color: ACCENT1, bold: true });
s7.addText([
  { text: "Compression 17 Go \u2192 287 Mo (deduplication)", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Validation numerique des resultats", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Normalisation des codes stations", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Imputation meteo par climatologie mensuelle", options: { bullet: true, fontSize: 13 } },
], { x: 0.6, y: 1.5, w: 4.2, h: 1.8, fontFace: "Calibri", color: TEXTE_SOMBRE, paraSpaceAfter: 6 });

// Colonne droite
s7.addText("Features construites (50+)", { x: 5.2, y: 1.1, w: 4.4, h: 0.4, fontSize: 16, fontFace: "Calibri", color: ACCENT1, bold: true });
s7.addText([
  { text: "17 features hydro-meteo (cumuls, rolling, jours secs)", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Lags temporels (1, 2, 3, 6, 12 mois)", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Rolling means (3, 6, 12 mois) + ecart-type", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Saisonnalite (sin/cos du mois) + trend", options: { bullet: true, breakLine: true, fontSize: 13 } },
  { text: "Contexte SIG (occupation sols, pente, geologie)", options: { bullet: true, fontSize: 13 } },
], { x: 5.2, y: 1.5, w: 4.4, h: 2.2, fontFace: "Calibri", color: TEXTE_SOMBRE, paraSpaceAfter: 6 });

// Code snippet
s7.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 3.6, w: 8.8, h: 1.6, fill: { color: "1E293B" }, shadow: mkShadow() });
s7.addText('# Aggregation mensuelle avec features temporelles\nst["sin_mois"] = np.sin(2 * np.pi * st["mois"] / 12)\nfor lag in [1, 2, 3, 6, 12]:\n    st[f"lag{lag}"] = st["resultat_model"].shift(lag)\nst["roll12"] = st["resultat_model"].rolling(12, min_periods=1).mean()', {
  x: 0.8, y: 3.7, w: 8.4, h: 1.4, fontSize: 11, fontFace: "Consolas", color: "A3E635",
});
s7.addNotes("Le preprocessing transforme 6 millions de lignes brutes en une table de 30 000 lignes avec 50+ features. Les features temporelles et meteorologiques sont les plus discriminantes.");

// =====================================================================
// SLIDES 8-12 — Les 5 Modeles ML
// =====================================================================
const modeles = [
  {
    nom: "LightGBM", type: "Modele global (Gradient Boosting)",
    principe: [
      "Gradient boosting par feuille (leaf-wise)",
      "Techniques GOSS + EFB pour la rapidite",
      "Gestion native des valeurs manquantes",
    ],
    avantages: ["3-5x plus rapide que XGBoost", "Exploite toutes les features (meteo, SIG)", "Meilleur modele dans la majorite des cas"],
    inconvenients: ["Surapprentissage sur petits jeux", "Moins interpretatble qu'un arbre simple"],
    metrique: "MAE < 10%", confiance: "Haute",
    couleur: "023E8A",
  },
  {
    nom: "XGBoost", type: "Modele global (Gradient Boosting)",
    principe: [
      "Gradient boosting par niveau (level-wise)",
      "Regularisation L1/L2 explicite",
      "Reference en sciences environnementales",
    ],
    avantages: ["Regularisation anti-surapprentissage", "Stable sur donnees bruitees", "Excellente gestion des interactions"],
    inconvenients: ["Plus lent que LightGBM", "Pas de gestion native des NaN"],
    metrique: "MAE 10-15%", confiance: "Haute",
    couleur: "0077B6",
  },
  {
    nom: "Random Forest", type: "Modele global (Bagging)",
    principe: [
      "Ensemble de 300 arbres independants",
      "Bootstrap + sous-echantillonnage de features",
      "Prediction = moyenne de tous les arbres",
    ],
    avantages: ["Robuste au surapprentissage sans tuning", "Feature importance interpretable", "Baseline fiable et stable"],
    inconvenients: ["Moins precis que gradient boosting", "Ne capture pas les tendances fines"],
    metrique: "Baseline", confiance: "Moyenne",
    couleur: "0096C7",
  },
  {
    nom: "Prophet", type: "Modele local (Series temporelles bayesiennes)",
    principe: [
      "Decomposition : tendance + saisonnalite + bruit",
      "Estimation bayesienne via Stan",
      "Intervalles de confiance natifs",
    ],
    avantages: ["Saisonnalite annuelle automatique", "Donnees manquantes tolerees", "Tres adapte aux donnees mensuelles"],
    inconvenients: ["Pas de features exogenes ici", "Necessite 18+ mois d'historique"],
    metrique: "Variable", confiance: "Moyenne",
    couleur: "00B4D8",
  },
  {
    nom: "SARIMA", type: "Modele local (Statistique classique)",
    principe: [
      "ARIMA + composante saisonniere (P,D,Q,s)",
      "Estimation par maximum de vraisemblance",
      "Benchmark statistique rigoureux",
    ],
    avantages: ["Coefficients AR/MA interpretables", "Intervalles analytiques", "Valide que le ML apporte un gain"],
    inconvenients: ["Hypothese de linearite", "Sensible aux ruptures de tendance"],
    metrique: "Benchmark", confiance: "Variable",
    couleur: "48CAE4",
  },
];

modeles.forEach((m) => {
  let slide = pres.addSlide();
  slide.background = { color: FOND_CLAIR };
  slide.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: m.couleur } });

  slide.addText(m.nom, {
    x: 0.6, y: 0.25, w: 5, h: 0.6, fontSize: 34, fontFace: "Georgia", color: m.couleur, bold: true, margin: 0,
  });
  slide.addText(m.type, {
    x: 0.6, y: 0.8, w: 5, h: 0.35, fontSize: 14, fontFace: "Calibri", color: GRIS, italic: true,
  });

  // Principes (gauche)
  slide.addText("Principe", { x: 0.6, y: 1.3, w: 4.2, h: 0.35, fontSize: 15, fontFace: "Calibri", color: TEXTE_SOMBRE, bold: true });
  const principeItems = m.principe.map((p, i) => ({
    text: p,
    options: { bullet: true, fontSize: 13, breakLine: i < m.principe.length - 1 },
  }));
  slide.addText(principeItems, {
    x: 0.6, y: 1.65, w: 4.2, h: 1.3, fontFace: "Calibri", color: TEXTE_SOMBRE, paraSpaceAfter: 6,
  });

  // Avantages / Inconvenients (droite)
  slide.addShape(pres.shapes.RECTANGLE, { x: 5.2, y: 1.3, w: 4.4, h: 3.2, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  slide.addText("\u2705 Avantages", { x: 5.4, y: 1.35, w: 4, h: 0.35, fontSize: 14, fontFace: "Calibri", color: "1B7A3D", bold: true });
  const avItems = m.avantages.map((a, i) => ({
    text: a,
    options: { bullet: true, fontSize: 12, color: TEXTE_SOMBRE, breakLine: i < m.avantages.length - 1 },
  }));
  slide.addText(avItems, { x: 5.4, y: 1.7, w: 4, h: 1.2, fontFace: "Calibri", paraSpaceAfter: 4 });

  slide.addText("\u274C Limites", { x: 5.4, y: 2.9, w: 4, h: 0.35, fontSize: 14, fontFace: "Calibri", color: "B91C1C", bold: true });
  const incItems = m.inconvenients.map((a, i) => ({
    text: a,
    options: { bullet: true, fontSize: 12, color: TEXTE_SOMBRE, breakLine: i < m.inconvenients.length - 1 },
  }));
  slide.addText(incItems, { x: 5.4, y: 3.25, w: 4, h: 1.0, fontFace: "Calibri", paraSpaceAfter: 4 });

  // Callout metrique en bas
  slide.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 4.5, w: 3, h: 0.8, fill: { color: m.couleur }, shadow: mkShadow() });
  slide.addText(m.metrique, { x: 0.6, y: 4.5, w: 3, h: 0.45, fontSize: 22, fontFace: "Georgia", color: TEXTE_CLAIR, bold: true, align: "center", valign: "middle" });
  slide.addText("Confiance : " + m.confiance, { x: 0.6, y: 4.9, w: 3, h: 0.35, fontSize: 12, fontFace: "Calibri", color: TEXTE_CLAIR, align: "center" });

  slide.addNotes(`${m.nom} : ${m.type}. ${m.principe.join(". ")}. Avantages : ${m.avantages.join(", ")}. Limites : ${m.inconvenients.join(", ")}.`);
});

// =====================================================================
// SLIDE 13 — Comparaison des modeles
// =====================================================================
let s13 = pres.addSlide();
s13.background = { color: FOND_CLAIR };
s13.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s13.addText("Comparaison des 5 modeles", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

s13.addTable([
  [
    { text: "Modele", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Type", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Vitesse", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Features", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Saisonnalite", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
    { text: "Intervalles", options: { fill: { color: ACCENT1 }, color: TEXTE_CLAIR, bold: true, fontSize: 12 } },
  ],
  [
    { text: "\u2B50 LightGBM", options: { bold: true, fontSize: 11, fill: { color: "E8F4FD" } } },
    { text: "Global", options: { fontSize: 11, fill: { color: "E8F4FD" } } },
    { text: "\u26A1 Rapide", options: { fontSize: 11, fill: { color: "E8F4FD" } } },
    { text: "Meteo+SIG+Lags", options: { fontSize: 11, fill: { color: "E8F4FD" } } },
    { text: "Encode (sin/cos)", options: { fontSize: 11, fill: { color: "E8F4FD" } } },
    { text: "Quantiles residus", options: { fontSize: 11, fill: { color: "E8F4FD" } } },
  ],
  [
    { text: "XGBoost", options: { bold: true, fontSize: 11 } },
    { text: "Global", options: { fontSize: 11 } },
    { text: "Moyen", options: { fontSize: 11 } },
    { text: "Meteo+SIG+Lags", options: { fontSize: 11 } },
    { text: "Encode (sin/cos)", options: { fontSize: 11 } },
    { text: "Quantiles residus", options: { fontSize: 11 } },
  ],
  [
    { text: "RandomForest", options: { bold: true, fontSize: 11 } },
    { text: "Global", options: { fontSize: 11 } },
    { text: "Moyen", options: { fontSize: 11 } },
    { text: "Meteo+SIG+Lags", options: { fontSize: 11 } },
    { text: "Encode (sin/cos)", options: { fontSize: 11 } },
    { text: "Quantiles residus", options: { fontSize: 11 } },
  ],
  [
    { text: "Prophet", options: { bold: true, fontSize: 11 } },
    { text: "Local", options: { fontSize: 11 } },
    { text: "Lent", options: { fontSize: 11 } },
    { text: "Aucune (univarie)", options: { fontSize: 11 } },
    { text: "\u2705 Automatique", options: { fontSize: 11 } },
    { text: "\u2705 Bayesiens", options: { fontSize: 11 } },
  ],
  [
    { text: "SARIMA", options: { bold: true, fontSize: 11 } },
    { text: "Local", options: { fontSize: 11 } },
    { text: "\u26A1 Rapide", options: { fontSize: 11 } },
    { text: "Aucune (univarie)", options: { fontSize: 11 } },
    { text: "\u2705 (P,D,Q,12)", options: { fontSize: 11 } },
    { text: "\u2705 Analytiques", options: { fontSize: 11 } },
  ],
], {
  x: 0.4, y: 1.2, w: 9.2, colW: [1.6, 1.0, 1.2, 2.0, 1.8, 1.6],
  border: { pt: 0.5, color: GRIS_CLAIR },
});

s13.addText("Selection automatique : le modele avec la plus faible MAE sur backtest walk-forward (3 folds) est retenu pour chaque couple station/parametre.", {
  x: 0.6, y: 4.2, w: 8.8, h: 0.8, fontSize: 13, fontFace: "Calibri", color: GRIS, italic: true,
});
s13.addNotes("Chaque modele a ses forces. La selection automatique par MAE garantit qu'on utilise toujours le meilleur pour chaque situation.");

// =====================================================================
// SLIDE 14 — Resultats
// =====================================================================
let s14 = pres.addSlide();
s14.background = { color: FOND_CLAIR };
s14.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s14.addText("Resultats detailles", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

// Stats callouts
const resStats = [
  { val: "57", label: "Stations predites", color: "023E8A" },
  { val: "32", label: "Parametres", color: "0077B6" },
  { val: "6 mois", label: "Horizon max", color: "0096C7" },
  { val: "5", label: "Modeles IA", color: "00B4D8" },
];
resStats.forEach((st, i) => {
  const xx = 0.5 + i * 2.35;
  s14.addShape(pres.shapes.RECTANGLE, { x: xx, y: 1.2, w: 2.1, h: 1.3, fill: { color: st.color }, shadow: mkShadow() });
  s14.addText(st.val, { x: xx, y: 1.3, w: 2.1, h: 0.7, fontSize: 32, fontFace: "Georgia", color: TEXTE_CLAIR, bold: true, align: "center", valign: "middle" });
  s14.addText(st.label, { x: xx, y: 2.0, w: 2.1, h: 0.4, fontSize: 12, fontFace: "Calibri", color: TEXTE_CLAIR, align: "center" });
});

// Classification qualite
s14.addText("Classification de qualite par seuils reglementaires :", { x: 0.6, y: 2.8, w: 9, h: 0.35, fontSize: 14, fontFace: "Calibri", color: TEXTE_SOMBRE, bold: true });
const qualClasses = [
  { classe: "Excellente", couleur: "27AE60", ex: "Nitrates < 10 mg/L" },
  { classe: "Bonne", couleur: "2ECC71", ex: "Nitrates 10-25 mg/L" },
  { classe: "Moyenne", couleur: "F39C12", ex: "Nitrates 25-50 mg/L" },
  { classe: "Mauvaise", couleur: "E74C3C", ex: "Nitrates 50-100 mg/L" },
  { classe: "Critique", couleur: "8E44AD", ex: "Nitrates > 100 mg/L" },
];
qualClasses.forEach((q, i) => {
  const xx = 0.5 + i * 1.85;
  s14.addShape(pres.shapes.RECTANGLE, { x: xx, y: 3.25, w: 1.65, h: 1.1, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s14.addShape(pres.shapes.RECTANGLE, { x: xx, y: 3.25, w: 1.65, h: 0.06, fill: { color: q.couleur } });
  s14.addText(q.classe, { x: xx, y: 3.35, w: 1.65, h: 0.45, fontSize: 14, fontFace: "Calibri", color: q.couleur, bold: true, align: "center", valign: "middle" });
  s14.addText(q.ex, { x: xx, y: 3.8, w: 1.65, h: 0.45, fontSize: 10, fontFace: "Calibri", color: GRIS, align: "center" });
});

s14.addText("Chaque prediction inclut : valeur, classe qualite, intervalle de confiance [q10-q90], probabilite de depassement", {
  x: 0.6, y: 4.6, w: 8.8, h: 0.5, fontSize: 12, fontFace: "Calibri", color: GRIS, italic: true,
});
s14.addNotes("Le systeme predit 57 stations x 32 parametres sur 6 mois. Chaque prediction est classifiee selon les seuils DCE avec un niveau de confiance.");

// =====================================================================
// SLIDE 15 — Feature Importance
// =====================================================================
let s15 = pres.addSlide();
s15.background = { color: FOND_CLAIR };
s15.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s15.addText("Variables les plus influentes", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

// Chart barres horizontales simulees
const features = [
  { name: "lag1 (valeur mois precedent)", pct: 95 },
  { name: "current_level", pct: 82 },
  { name: "roll12 (moyenne annuelle)", pct: 70 },
  { name: "sin_mois (saisonnalite)", pct: 62 },
  { name: "precip_sum_mois_mm", pct: 48 },
  { name: "temp_moy_mois_c", pct: 42 },
  { name: "pluie_cumul_30j_fin", pct: 35 },
  { name: "pct_Cultures (SIG)", pct: 28 },
];
features.forEach((f, i) => {
  const yy = 1.2 + i * 0.5;
  const barW = (f.pct / 100) * 4.5;
  s15.addText(f.name, { x: 0.6, y: yy, w: 3.5, h: 0.4, fontSize: 12, fontFace: "Calibri", color: TEXTE_SOMBRE, align: "right", valign: "middle" });
  s15.addShape(pres.shapes.RECTANGLE, { x: 4.3, y: yy + 0.05, w: barW, h: 0.3, fill: { color: ACCENT1 } });
  s15.addText(f.pct + "%", { x: 4.3 + barW + 0.1, y: yy, w: 0.8, h: 0.4, fontSize: 11, fontFace: "Calibri", color: GRIS, valign: "middle" });
});

s15.addText("Interpretation : les lags temporels dominent, confirmant l'inertie des systemes hydrologiques. La meteorologie et l'occupation des sols apportent un signal complementaire significatif.", {
  x: 0.6, y: 5.0, w: 8.8, h: 0.5, fontSize: 12, fontFace: "Calibri", color: GRIS, italic: true,
});
s15.addNotes("Les lags temporels sont les features les plus importantes, ce qui est coherent avec l'inertie des systemes hydrologiques. La meteo arrive en 5e-7e position.");

// =====================================================================
// SLIDE 16 — Dashboard
// =====================================================================
let s16 = pres.addSlide();
s16.background = { color: FOND_CLAIR };
s16.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s16.addText("Dashboard interactif", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

const pages = [
  { nom: "Page d'accueil", desc: "Statistiques dynamiques, navigation vers les 3 modules", icon: "\u{1F3E0}" },
  { nom: "Carte interactive", desc: "Leaflet.js, qualite par station, derniere mesure", icon: "\u{1F5FA}" },
  { nom: "Analyse scientifique", desc: "Chart.js, series temporelles, comparaison multi-modeles, export PDF", icon: "\u{1F4CA}" },
  { nom: "Methodologie", desc: "Sources, seuils reglementaires, description des modeles", icon: "\u{1F4D6}" },
];
pages.forEach((p, i) => {
  const xx = 0.4 + i * 2.4;
  s16.addShape(pres.shapes.RECTANGLE, { x: xx, y: 1.2, w: 2.15, h: 2.8, fill: { color: "FFFFFF" }, shadow: mkShadow() });
  s16.addText(p.icon, { x: xx, y: 1.3, w: 2.15, h: 0.8, fontSize: 36, align: "center", valign: "middle" });
  s16.addText(p.nom, { x: xx + 0.15, y: 2.1, w: 1.85, h: 0.45, fontSize: 14, fontFace: "Calibri", color: TEXTE_SOMBRE, bold: true, align: "center" });
  s16.addText(p.desc, { x: xx + 0.15, y: 2.55, w: 1.85, h: 1.2, fontSize: 11, fontFace: "Calibri", color: GRIS, align: "center" });
});

s16.addText("Technologies : HTML5 + CSS glassmorphism + Chart.js + PapaParse + Leaflet.js", {
  x: 0.6, y: 4.4, w: 8.8, h: 0.4, fontSize: 13, fontFace: "Calibri", color: ACCENT1, bold: true,
});
s16.addText("Le dashboard est servi via HTTP et charge dynamiquement master_table.csv (30K lignes) et predictions.json (4 Mo).", {
  x: 0.6, y: 4.8, w: 8.8, h: 0.4, fontSize: 12, fontFace: "Calibri", color: GRIS, italic: true,
});
s16.addNotes("Le dashboard offre 4 niveaux de lecture : grand public (carte), scientifique (analyse), methodologique (documentation), et statistique (accueil).");

// =====================================================================
// SLIDE 17 — Limites & Perspectives
// =====================================================================
let s17 = pres.addSlide();
s17.background = { color: FOND_CLAIR };
s17.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.06, fill: { color: ACCENT1 } });
s17.addText("Limites & Perspectives", {
  x: 0.6, y: 0.3, w: 9, h: 0.7, fontSize: 30, fontFace: "Georgia", color: TEXTE_SOMBRE, bold: true, margin: 0,
});

// Colonne gauche — Limites
s17.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.2, w: 4.3, h: 3.5, fill: { color: "FFFFFF" }, shadow: mkShadow() });
s17.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.2, w: 4.3, h: 0.06, fill: { color: "E74C3C" } });
s17.addText("Limites actuelles", { x: 0.7, y: 1.35, w: 3.9, h: 0.4, fontSize: 16, fontFace: "Calibri", color: "E74C3C", bold: true });
s17.addText([
  { text: "Couverture irreguliere des parametres rares (metaux, pesticides)", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Incertitude croissante au-dela de 3 mois", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Evenements extremes non anticipes (crues, pollutions accidentelles)", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Contexte SIG dependant d'ArcGIS Pro (cout de licence)", options: { bullet: true, fontSize: 12 } },
], { x: 0.7, y: 1.8, w: 3.9, h: 2.6, fontFace: "Calibri", color: TEXTE_SOMBRE, paraSpaceAfter: 8 });

// Colonne droite — Perspectives
s17.addShape(pres.shapes.RECTANGLE, { x: 5.2, y: 1.2, w: 4.3, h: 3.5, fill: { color: "FFFFFF" }, shadow: mkShadow() });
s17.addShape(pres.shapes.RECTANGLE, { x: 5.2, y: 1.2, w: 4.3, h: 0.06, fill: { color: "27AE60" } });
s17.addText("Ameliorations futures", { x: 5.4, y: 1.35, w: 3.9, h: 0.4, fontSize: 16, fontFace: "Calibri", color: "27AE60", bold: true });
s17.addText([
  { text: "Integration de capteurs IoT temps reel", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Deep Learning (LSTM/Transformers) pour les longues series", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Features satellitaires (NDVI, turbidite Sentinel-2)", options: { bullet: true, breakLine: true, fontSize: 12 } },
  { text: "Deploiement Docker + scheduler mensuel automatise", options: { bullet: true, fontSize: 12 } },
], { x: 5.4, y: 1.8, w: 3.9, h: 2.6, fontFace: "Calibri", color: TEXTE_SOMBRE, paraSpaceAfter: 8 });
s17.addNotes("Les principales limites concernent la couverture des donnees et l'horizon de prediction. Les perspectives incluent le temps reel et le deep learning.");

// =====================================================================
// SLIDE 18 — Conclusion (fond sombre)
// =====================================================================
let s18 = pres.addSlide();
s18.background = { color: FOND_SOMBRE };
s18.addShape(pres.shapes.RECTANGLE, { x: 0, y: 5.545, w: 10, h: 0.08, fill: { color: ACCENT2 } });

s18.addText("Conclusion", {
  x: 0.6, y: 0.4, w: 9, h: 0.7, fontSize: 36, fontFace: "Georgia", color: TEXTE_CLAIR, bold: true, margin: 0,
});

const conclusions = [
  { icon: "\u{1F4A7}", text: "Un systeme predictif operationnel pour la qualite des eaux, exploitant 20 ans de donnees et 5 modeles IA" },
  { icon: "\u{1F52C}", text: "Selection automatique du meilleur modele par backtest, garantissant la fiabilite pour chaque station" },
  { icon: "\u{1F30D}", text: "Un outil d'aide a la decision pour la protection des ressources en eau du territoire" },
];
conclusions.forEach((c, i) => {
  const yy = 1.5 + i * 1.2;
  s18.addShape(pres.shapes.RECTANGLE, { x: 0.8, y: yy, w: 8.4, h: 0.9, fill: { color: ACCENT1, transparency: 70 } });
  s18.addText(c.icon, { x: 1.0, y: yy, w: 0.8, h: 0.9, fontSize: 28, valign: "middle", align: "center" });
  s18.addText(c.text, { x: 1.9, y: yy, w: 7.1, h: 0.9, fontSize: 16, fontFace: "Calibri", color: TEXTE_CLAIR, valign: "middle" });
});

s18.addText("Proteger l'eau, c'est proteger l'avenir.", {
  x: 0.6, y: 4.8, w: 8.8, h: 0.5, fontSize: 18, fontFace: "Georgia", color: ACCENT2, italic: true, align: "center",
});
s18.addNotes("En conclusion, VisEauOise est un systeme predictif operationnel qui combine ingenierie de donnees, ML et geomatique pour surveiller la qualite des eaux.");

// =====================================================================
// SLIDE 19 — Questions (fond sombre)
// =====================================================================
let s19 = pres.addSlide();
s19.background = { color: FOND_SOMBRE };
s19.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.08, fill: { color: ACCENT2 } });
s19.addShape(pres.shapes.OVAL, { x: 2, y: 1, w: 6, h: 6, fill: { color: ACCENT1, transparency: 90 } });

s19.addText("Merci pour votre attention", {
  x: 0.5, y: 1.2, w: 9, h: 1, fontSize: 38, fontFace: "Georgia", color: TEXTE_CLAIR, bold: true, align: "center", valign: "middle",
});
s19.addText("Place aux questions", {
  x: 0.5, y: 2.4, w: 9, h: 0.8, fontSize: 24, fontFace: "Calibri", color: ACCENT2, align: "center", valign: "middle",
});
s19.addText("\u2753", { x: 4.2, y: 3.4, w: 1.6, h: 1.2, fontSize: 64, align: "center", valign: "middle" });

s19.addText("Projet VisEauOise  |  MIR 2024-2025  |  UniLaSalle Beauvais", {
  x: 0.5, y: 4.8, w: 9, h: 0.4, fontSize: 13, fontFace: "Calibri", color: GRIS, align: "center",
});
s19.addNotes("Merci. Je suis pret a repondre a vos questions.");

// =====================================================================
// GENERATION
// =====================================================================
pres.writeFile({ fileName: "C:\\VisEauOise\\docs\\presentation_VisEauOise.pptx" })
  .then(() => {
    console.log("Presentation generee : docs/presentation_VisEauOise.pptx");
    console.log("19 slides creees avec notes du presentateur.");
  })
  .catch(err => console.error("Erreur:", err));
