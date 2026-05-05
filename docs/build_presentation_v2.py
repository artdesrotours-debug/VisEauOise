"""
Generateur de la presentation VisEauOise v2 (28 slides, ~30 min de soutenance).

Conception : design sobre et professionnel, palette bleu fonce / bleu clair / blanc.
Donnees a jour issues de data/processed/predictions.json (run du 2026-04-17).
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

# ---------------------------------------------------------------------------
# Palette et constantes de design
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0E, 0x2A, 0x47)        # bleu fonce - titres
ACCENT = RGBColor(0x21, 0x6E, 0xC4)      # bleu acier - accents
LIGHT = RGBColor(0xE8, 0xF1, 0xFA)       # bleu pale - fonds bandeaux
GREY = RGBColor(0x55, 0x5F, 0x6D)        # gris texte secondaire
DARK = RGBColor(0x1B, 0x1F, 0x27)        # noir doux - texte courant
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
ORANGE = RGBColor(0xE0, 0x7B, 0x00)
RED = RGBColor(0xC0, 0x39, 0x2B)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_solid_fill(shape, rgb):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb
    shape.line.fill.background()


def add_rect(slide, x, y, w, h, color):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    set_solid_fill(sh, color)
    sh.shadow.inherit = False
    return sh


def add_text(slide, x, y, w, h, text, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT, font="Calibri"):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = font
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=16, color=DARK, line_spacing=1.25):
    """items : liste de str ou tuples (str, indent_level)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, it in enumerate(items):
        if isinstance(it, tuple):
            text, lvl = it
        else:
            text, lvl = it, 0
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        bullet_char = "  " * lvl + ("- " if lvl == 0 else "* ")
        run = p.add_run()
        run.text = bullet_char + text
        run.font.size = Pt(size - lvl)
        run.font.name = "Calibri"
        run.font.color.rgb = color if lvl == 0 else GREY
    return tb


def slide_title_bar(slide, title, subtitle=None, part_num=None):
    """Bandeau en haut de chaque slide de contenu."""
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.05), NAVY)
    add_rect(slide, 0, Inches(1.05), SLIDE_W, Inches(0.06), ACCENT)
    add_text(slide, Inches(0.5), Inches(0.20), Inches(11.5), Inches(0.6), title,
             size=26, bold=True, color=WHITE)
    if subtitle:
        add_text(slide, Inches(0.5), Inches(0.62), Inches(11.5), Inches(0.4), subtitle,
                 size=13, color=LIGHT)
    if part_num:
        add_text(slide, Inches(11.7), Inches(0.20), Inches(1.3), Inches(0.6), part_num,
                 size=12, bold=True, color=LIGHT, align=PP_ALIGN.RIGHT)


def slide_footer(slide, page_num, total=28):
    add_rect(slide, 0, Inches(7.18), SLIDE_W, Inches(0.32), LIGHT)
    add_text(slide, Inches(0.5), Inches(7.20), Inches(8), Inches(0.3),
             "VisEauOise - Soutenance MIR 2024-2025 - UniLaSalle Beauvais",
             size=10, color=GREY)
    add_text(slide, Inches(11.0), Inches(7.20), Inches(2), Inches(0.3),
             f"{page_num} / {total}",
             size=10, color=GREY, align=PP_ALIGN.RIGHT)


def new_content_slide(prs, title, subtitle=None, part_num=None, page=None, total=28):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE)
    slide_title_bar(s, title, subtitle, part_num)
    slide_footer(s, page, total)
    return s


def add_card(slide, x, y, w, h, title, body_lines, accent=ACCENT, title_color=NAVY):
    """Carte rectangulaire avec titre + texte."""
    add_rect(slide, x, y, w, h, LIGHT)
    add_rect(slide, x, y, Inches(0.12), h, accent)
    add_text(slide, x + Inches(0.25), y + Inches(0.1), w - Inches(0.3), Inches(0.4),
             title, size=14, bold=True, color=title_color)
    cur_y = y + Inches(0.55)
    for line in body_lines:
        add_text(slide, x + Inches(0.25), cur_y, w - Inches(0.3), Inches(0.3),
                 line, size=11, color=DARK)
        cur_y += Inches(0.28)


def add_metric_box(slide, x, y, w, h, value, label, color=ACCENT):
    add_rect(slide, x, y, w, h, LIGHT)
    add_rect(slide, x, y, w, Inches(0.08), color)
    add_text(slide, x, y + Inches(0.25), w, Inches(0.7),
             value, size=28, bold=True, color=color, align=PP_ALIGN.CENTER)
    add_text(slide, x, y + Inches(1.0), w, Inches(0.4),
             label, size=11, color=GREY, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Construction des slides
# ---------------------------------------------------------------------------

def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    TOTAL = 28

    # ------- SLIDE 1 : TITRE -------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    # bande accent verticale
    add_rect(s, 0, 0, Inches(0.5), SLIDE_H, ACCENT)
    add_text(s, Inches(1.2), Inches(2.0), Inches(11), Inches(1),
             "VisEauOise", size=66, bold=True, color=WHITE)
    add_text(s, Inches(1.2), Inches(3.1), Inches(11), Inches(0.6),
             "Prediction multi-modeles de la qualite de l'eau",
             size=28, color=LIGHT)
    add_text(s, Inches(1.2), Inches(3.7), Inches(11), Inches(0.5),
             "du territoire du Beauvaisis",
             size=22, color=LIGHT)
    add_rect(s, Inches(1.2), Inches(4.5), Inches(2), Inches(0.05), ACCENT)
    add_text(s, Inches(1.2), Inches(4.7), Inches(11), Inches(0.4),
             "Memoire d'Ingenieur Recherche - MIR 2024-2025",
             size=16, color=WHITE)
    add_text(s, Inches(1.2), Inches(5.1), Inches(11), Inches(0.4),
             "UniLaSalle Beauvais - Departement Geosciences & Environnement",
             size=14, color=LIGHT)
    add_text(s, Inches(1.2), Inches(6.5), Inches(11), Inches(0.4),
             "Avril 2026",
             size=14, color=LIGHT)

    # ------- SLIDE 2 : SOMMAIRE -------
    s = new_content_slide(prs, "Sommaire", "Plan de la soutenance", page=2, total=TOTAL)
    parts = [
        ("1", "Contexte scientifique & objectifs", "Enjeux, cadre reglementaire, territoire"),
        ("2", "Acquisition et preparation des donnees", "4 sources, pipeline, feature engineering"),
        ("3", "Modeles de Machine Learning", "5 modeles, validation, selection"),
        ("4", "Architecture logicielle & dashboard", "Configuration, package Python, visualisation"),
    ]
    y = Inches(1.6)
    for num, title, sub in parts:
        add_rect(s, Inches(1.0), y, Inches(0.9), Inches(1.0), ACCENT)
        add_text(s, Inches(1.0), y + Inches(0.20), Inches(0.9), Inches(0.6),
                 num, size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_rect(s, Inches(2.0), y, Inches(10.0), Inches(1.0), LIGHT)
        add_text(s, Inches(2.2), y + Inches(0.10), Inches(9.5), Inches(0.45),
                 title, size=20, bold=True, color=NAVY)
        add_text(s, Inches(2.2), y + Inches(0.55), Inches(9.5), Inches(0.40),
                 sub, size=13, color=GREY)
        y += Inches(1.20)
    add_text(s, Inches(1.0), Inches(6.7), Inches(11), Inches(0.4),
             "Conclusion - Limites - Perspectives", size=14, bold=True, color=NAVY,
             align=PP_ALIGN.CENTER)

    # ------- SLIDE 3 : PARTIE 1 - INTRO -------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    add_rect(s, 0, Inches(3.4), SLIDE_W, Inches(0.06), ACCENT)
    add_text(s, Inches(0.5), Inches(2.7), Inches(12), Inches(0.7),
             "PARTIE 1", size=20, color=LIGHT, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(3.6), Inches(12), Inches(1.0),
             "Contexte scientifique & objectifs",
             size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.7), Inches(12), Inches(0.5),
             "Pourquoi predire la qualite de l'eau et avec quelle finalite ?",
             size=18, color=LIGHT, align=PP_ALIGN.CENTER)
    slide_footer(s, 3, TOTAL)

    # ------- SLIDE 4 : ENJEUX SCIENTIFIQUES -------
    s = new_content_slide(prs, "Enjeux scientifiques de la qualite de l'eau",
                          "Un defi mondial, un cadre reglementaire europeen", "Partie 1 / 4",
                          page=4, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.4), Inches(12), Inches(0.4),
             "Constat", size=16, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(1.8), Inches(12), Inches(1.4), [
        "2,2 milliards de personnes n'ont pas acces a une eau potable geree de maniere securisee (OMS, 2023).",
        "En Europe, 60 % des masses d'eau de surface n'atteignent pas le bon etat ecologique vise par la DCE.",
        "Les nitrates, pesticides et metaux lourds restent les trois principales pressions agricoles et industrielles.",
    ], size=14)
    add_text(s, Inches(0.5), Inches(3.5), Inches(12), Inches(0.4),
             "Cadre reglementaire structurant", size=16, bold=True, color=ACCENT)
    add_card(s, Inches(0.7), Inches(4.0), Inches(6.0), Inches(2.7),
             "Directive Cadre sur l'Eau (DCE 2000/60/CE)",
             [
                 "Objectif : bon etat chimique et ecologique des",
                 "masses d'eau de surface et souterraines.",
                 "5 classes de qualite : Excellente, Bonne, Moyenne,",
                 "Mauvaise, Critique.",
                 "Application en France via le code de l'environnement",
                 "et les SDAGE des agences de l'eau.",
             ])
    add_card(s, Inches(7.0), Inches(4.0), Inches(5.8), Inches(2.7),
             "Reglementations connexes",
             [
                 "Directive Nitrates 91/676/CEE.",
                 "Directive Eaux Residuaires Urbaines.",
                 "Reglement REACH (substances chimiques).",
                 "Plan Ecophyto II+ (pesticides).",
                 "Strategie nationale biodiversite 2030.",
             ], accent=GREEN)

    # ------- SLIDE 5 : 5 CLASSES + 32 PARAMETRES -------
    s = new_content_slide(prs, "5 classes de qualite, 32 parametres surveilles",
                          "Operationnalisation de la DCE dans VisEauOise", "Partie 1 / 4",
                          page=5, total=TOTAL)
    # 5 classes
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "Echelle de qualite (5 classes)", size=15, bold=True, color=ACCENT)
    classes = [
        ("Excellente", GREEN),
        ("Bonne", RGBColor(0x76, 0xC8, 0x93)),
        ("Moyenne", RGBColor(0xF2, 0xCB, 0x55)),
        ("Mauvaise", ORANGE),
        ("Critique", RED),
    ]
    cw = Inches(2.45)
    cx = Inches(0.5)
    for name, col in classes:
        add_rect(s, cx, Inches(1.75), cw, Inches(0.55), col)
        add_text(s, cx, Inches(1.82), cw, Inches(0.4),
                 name, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        cx += cw + Inches(0.05)
    # 4 categories de parametres
    add_text(s, Inches(0.5), Inches(2.65), Inches(12), Inches(0.4),
             "32 parametres organises en 4 categories", size=15, bold=True, color=ACCENT)
    cats = [
        ("11 parametres physico-chimiques",
         "pH, conductivite, oxygene dissous,\nturbidite, MES, temperature,\nDBO5, DCO, COT, COD, COP",
         ACCENT),
        ("6 nutriments",
         "Nitrates, nitrites, ammonium,\nphosphates, ortho-phosphates,\nazote Kjeldahl",
         GREEN),
        ("8 metaux lourds",
         "Plomb, cadmium, mercure, arsenic,\nchrome, cuivre, nickel, zinc",
         ORANGE),
        ("7 pesticides",
         "Atrazine, glyphosate, AMPA,\nmetolachlore, isoproturon,\ndiuron, simazine",
         RED),
    ]
    cx = Inches(0.5)
    for title, body, col in cats:
        add_card(s, cx, Inches(3.2), Inches(3.0), Inches(3.2), title, body.split("\n"), accent=col)
        cx += Inches(3.10)
    add_text(s, Inches(0.5), Inches(6.6), Inches(12), Inches(0.4),
             "Source des seuils : SEQ-Eau, arretes ministeriels DCE, recommandations OMS et UE.",
             size=12, color=GREY, align=PP_ALIGN.CENTER)

    # ------- SLIDE 6 : TERRITOIRE -------
    s = new_content_slide(prs, "Le territoire d'etude : le Beauvaisis",
                          "Un terrain representatif des problematiques regionales", "Partie 1 / 4",
                          page=6, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.0), Inches(2.6),
             "Geographie & climat",
             [
                 "Centre : Beauvais (49.43 N - 2.08 E).",
                 "Rayon d'analyse : 40 km.",
                 "Climat oceanique tempere, ~700 mm/an.",
                 "Topographie : plateau picard, vallees de l'Oise,",
                 "du Therain et de l'Avelon.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Geologie & hydrogeologie",
             [
                 "Sous-sol craie senonienne et alluvions.",
                 "Aquifere de la craie : ressource principale",
                 "en eau potable du Beauvaisis.",
                 "Vulnerabilite forte : infiltration rapide,",
                 "risque eleve de transfert des polluants.",
             ], accent=GREEN)
    add_card(s, Inches(0.5), Inches(4.15), Inches(6.0), Inches(2.5),
             "Pressions anthropiques",
             [
                 "Agriculture intensive (cereales, betterave).",
                 "Industrie agro-alimentaire et papetiere.",
                 "Urbanisation autour de l'A16 et de la N31.",
                 "Stations d'epuration : 18 sur la zone.",
             ], accent=ORANGE)
    add_card(s, Inches(6.7), Inches(4.15), Inches(6.1), Inches(2.5),
             "Pourquoi ce choix de territoire ?",
             [
                 "Densite raisonnable de stations Hub'Eau (143).",
                 "Pressions multifactorielles representatives.",
                 "Donnees publiques disponibles sur 20 ans.",
                 "Ancrage local UniLaSalle - terrain pedagogique.",
             ], accent=ACCENT)

    # ------- SLIDE 7 : OBJECTIFS SCIENTIFIQUES -------
    s = new_content_slide(prs, "Objectifs scientifiques du projet",
                          "De la donnee brute a une aide a la decision", "Partie 1 / 4",
                          page=7, total=TOTAL)
    objs = [
        ("Objectif 1 - Centraliser",
         ["Aggreger 4 sources publiques heterogenes en un",
          "referentiel unique (master_table.csv).",
          "Couvrir 20 ans d'historique sur 32 parametres."], ACCENT),
        ("Objectif 2 - Modeliser",
         ["Predire l'evolution mensuelle de chaque parametre",
          "a 6 et 12 mois (court / long terme).",
          "Comparer plusieurs familles d'algorithmes."], GREEN),
        ("Objectif 3 - Valider",
         ["Backtest walk-forward 3 plis sur donnees reelles.",
          "Selection objective du meilleur modele par MAE.",
          "Calcul d'un indicateur de confiance par prediction."], ORANGE),
        ("Objectif 4 - Diffuser",
         ["Dashboard HTML interactif accessible au public.",
          "Code open-source, reproductible (Python + YAML).",
          "Restitution scientifique et pedagogique."], NAVY),
    ]
    y = Inches(1.4)
    for i, (t, body, col) in enumerate(objs):
        x = Inches(0.5) if i % 2 == 0 else Inches(6.7)
        if i == 2:
            y = Inches(4.0)
        if i == 3:
            x = Inches(6.7)
        add_card(s, x, y, Inches(6.1), Inches(2.5), t, body, accent=col)

    # ------- SLIDE 8 : PARTIE 2 - INTRO -------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    add_rect(s, 0, Inches(3.4), SLIDE_W, Inches(0.06), ACCENT)
    add_text(s, Inches(0.5), Inches(2.7), Inches(12), Inches(0.7),
             "PARTIE 2", size=20, color=LIGHT, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(3.6), Inches(12), Inches(1.0),
             "Acquisition et preparation des donnees",
             size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.7), Inches(12), Inches(0.5),
             "Quatre sources, un pipeline robuste, des features pertinentes",
             size=18, color=LIGHT, align=PP_ALIGN.CENTER)
    slide_footer(s, 8, TOTAL)

    # ------- SLIDE 9 : VUE D'ENSEMBLE 4 SOURCES -------
    s = new_content_slide(prs, "Une chaine d'acquisition multi-sources",
                          "4 sources publiques fusionnees en un referentiel commun", "Partie 2 / 4",
                          page=9, total=TOTAL)
    sources = [
        ("Hub'Eau", "API Eaufrance",
         ["Mesures qualite eaux", "de surface", "143 stations", "20 ans d'historique"], ACCENT),
        ("Open-Meteo", "API meteo libre",
         ["Donnees climatiques", "horaires", "Temp., precip., vent,", "humidite"], GREEN),
        ("ADES", "Banque BRGM",
         ["Niveaux pieziometriques", "Eaux souterraines", "Aquifere de la craie", "Mensuel"], ORANGE),
        ("SIG", "ArcGIS Pro",
         ["Sentinel-2 (NDVI)", "Copernicus CLC", "Occupation du sol", "Stations d'epuration"], NAVY),
    ]
    cx = Inches(0.5)
    for name, sub, lines, col in sources:
        add_card(s, cx, Inches(1.4), Inches(3.05), Inches(3.5), name, [sub, ""] + lines, accent=col)
        cx += Inches(3.15)
    # Schema simple sous forme de fleches
    y = Inches(5.3)
    add_rect(s, Inches(0.5), y, Inches(12.3), Inches(0.9), LIGHT)
    add_text(s, Inches(0.7), y + Inches(0.10), Inches(11.9), Inches(0.4),
             "Convergence vers le referentiel unifie",
             size=14, bold=True, color=NAVY)
    add_text(s, Inches(0.7), y + Inches(0.45), Inches(11.9), Inches(0.4),
             "Hub'Eau + Open-Meteo + ADES + SIG -> master_table.csv (1 ligne = 1 mesure enrichie)",
             size=13, color=DARK)
    add_text(s, Inches(0.5), Inches(6.5), Inches(12.3), Inches(0.5),
             "Apres consolidation : ~30 000 mesures, ~50 features par ligne, format pret a l'emploi pour le ML.",
             size=12, color=GREY, align=PP_ALIGN.CENTER)

    # ------- SLIDE 10 : HUB'EAU DETAIL -------
    s = new_content_slide(prs, "Source 1 - Hub'Eau (API Eaufrance)",
                          "La colonne vertebrale des donnees qualite", "Partie 2 / 4",
                          page=10, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Caracteristiques de l'API",
             [
                 "API REST publique : hubeau.eaufrance.fr",
                 "Endpoints utilises : /qualite_rivieres/stations",
                 "et /qualite_rivieres/analyse_pc.",
                 "Filtres geographiques (lat/lon/rayon) et temporels.",
                 "Pagination cursor-based, format JSON.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Donnees collectees",
             [
                 "143 stations dans un rayon de 40 km autour",
                 "de Beauvais.",
                 "Historique 2006 - 2026 (20 ans).",
                 "32 parametres selectionnes parmi des centaines.",
                 "Resultats normalises (mg/L, microg/L, NTU, etc.).",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Strategie d'acquisition", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4), [
        "Decoupage temporel par fenetres glissantes pour respecter la limite de 20 000 lignes par requete.",
        "Reprise sur erreur (retry exponentiel) et journalisation systematique des codes HTTP.",
        "Stockage brut en CSV horodate dans data/raw/ (preservation de la tracabilite).",
        "Agregation mensuelle posterieure : cohabitation de mesures journalieres et mensuelles.",
    ], size=13)

    # ------- SLIDE 11 : OPEN-METEO -------
    s = new_content_slide(prs, "Source 2 - Open-Meteo (donnees climatiques)",
                          "Pourquoi enrichir avec la meteo ?", "Partie 2 / 4",
                          page=11, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "Hypothese scientifique", size=15, bold=True, color=ACCENT)
    add_text(s, Inches(0.7), Inches(1.7), Inches(12), Inches(0.7),
             "La qualite de l'eau de surface depend fortement des conditions climatiques (lessivage, dilution, "
             "biodegradation, evaporation). Integrer la meteo doit ameliorer le pouvoir predictif.",
             size=13, color=DARK)
    add_card(s, Inches(0.5), Inches(2.7), Inches(6.1), Inches(2.4),
             "Variables collectees (horaires)",
             [
                 "Temperature de l'air (degC).",
                 "Precipitations cumulees (mm).",
                 "Humidite relative (%).",
                 "Vitesse du vent (km/h).",
                 "Rayonnement solaire (W/m2).",
             ])
    add_card(s, Inches(6.7), Inches(2.7), Inches(6.1), Inches(2.4),
             "Agregations utilisees",
             [
                 "Moyennes / sommes mensuelles par parametre.",
                 "Cumuls glissants 3, 6, 12 mois.",
                 "Indices de stress thermique et hydrique.",
                 "Anomalies par rapport a la normale 30 ans.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(5.3), Inches(12), Inches(0.4),
             "Avantages d'Open-Meteo", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(5.7), Inches(12), Inches(1.4), [
        "API gratuite, sans cle, donnees ECMWF + Meteo France assimilees (resolution 11 km).",
        "Couverture historique (1940+) et previsions a 16 jours, ideal pour de la prediction.",
    ], size=13)

    # ------- SLIDE 12 : ADES + SIG -------
    s = new_content_slide(prs, "Sources 3 & 4 - Eaux souterraines et SIG",
                          "Contexte hydrogeologique et spatial", "Partie 2 / 4",
                          page=12, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.5),
             "Source 3 - ADES (BRGM)",
             [
                 "Banque nationale d'Acces aux Donnees sur les",
                 "Eaux Souterraines.",
                 "Niveaux pieziometriques de l'aquifere de la craie.",
                 "Indicateur indirect de la recharge et donc des",
                 "transferts de polluants vers les rivieres.",
             ], accent=ORANGE)
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.5),
             "Source 4 - SIG (ArcGIS Pro)",
             [
                 "Sentinel-2 : indices NDVI / NDWI mensuels.",
                 "Copernicus CLC : occupation du sol (cultures,",
                 "foret, urbain, eau).",
                 "Reseau hydrographique BD Carthage.",
                 "Position des STEP (stations d'epuration).",
             ], accent=NAVY)
    add_text(s, Inches(0.5), Inches(4.1), Inches(12), Inches(0.4),
             "Integration dans le referentiel", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.5), Inches(12), Inches(2.5), [
        "Chaque station Hub'Eau est geolocalisee puis enrichie par jointure spatiale (script 04c_master_sig.py).",
        "Variables ajoutees : NDVI moyen 1 km, % surface agricole, distance a la STEP la plus proche, etc.",
        "Pourquoi ces ajouts ? Capter la pression anthropique et le contexte paysager autour de chaque station.",
        "Resultat : ~50 features par mesure au lieu de la dizaine fournie par Hub'Eau seul.",
    ], size=13)

    # ------- SLIDE 13 : PIPELINE ARCHITECTURE -------
    s = new_content_slide(prs, "Pipeline d'acquisition - Architecture modulaire",
                          "Du brut a la prediction en 6 etapes reproductibles", "Partie 2 / 4",
                          page=13, total=TOTAL)
    steps = [
        ("01", "stations.py",      "Liste des stations Hub'Eau\n(zone, rayon)"),
        ("02", "analyses.py",      "Telechargement des analyses\nphysico-chimiques"),
        ("03", "meteo.py",         "Recuperation Open-Meteo\nhoraire -> mensuel"),
        ("04", "master/build.py",  "Fusion source -> master_table\n+ correctifs + jointures SIG"),
        ("05", "compression.py",   "Dedoublonnage, normalisation\ndes unites, agregation"),
        ("06", "ml/pipeline.py",   "Entrainement, validation,\npredictions, export JSON"),
    ]
    cw = Inches(2.05)
    cx = Inches(0.4)
    for num, mod, desc in steps:
        add_rect(s, cx, Inches(1.5), cw, Inches(0.55), ACCENT)
        add_text(s, cx, Inches(1.55), cw, Inches(0.45),
                 f"Etape {num}", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_rect(s, cx, Inches(2.05), cw, Inches(2.6), LIGHT)
        add_text(s, cx + Inches(0.1), Inches(2.15), cw - Inches(0.2), Inches(0.5),
                 mod, size=13, bold=True, color=NAVY)
        add_text(s, cx + Inches(0.1), Inches(2.55), cw - Inches(0.2), Inches(2.0),
                 desc, size=11, color=DARK)
        cx += cw + Inches(0.05)
    add_text(s, Inches(0.5), Inches(4.9), Inches(12), Inches(0.4),
             "Trois principes architecturaux", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(5.3), Inches(12), Inches(1.8), [
        "Une etape = un module, idempotent, journalise (logs/).",
        "Configuration centralisee (config.yaml) - aucun chemin code en dur.",
        "Package Python installable (pip install -e .) avec 8 entry points CLI.",
    ], size=13)

    # ------- SLIDE 14 : COMPRESSION -------
    s = new_content_slide(prs, "Compression et nettoyage des donnees",
                          "Reduire le volume sans perdre l'information", "Partie 2 / 4",
                          page=14, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "Probleme initial", size=15, bold=True, color=RED)
    add_bullets(s, Inches(0.7), Inches(1.7), Inches(12), Inches(1.0), [
        "Hub'Eau renvoie des doublons (multi-laboratoires, multi-fractions analytiques, multi-unites).",
        "Volume brut : ~17 Go cumules sur 20 ans, illisible et redondant.",
    ], size=13)
    add_text(s, Inches(0.5), Inches(3.0), Inches(12), Inches(0.4),
             "Strategie de compression (script 05)", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(3.4), Inches(12), Inches(2.4), [
        "Cle de dedoublonnage : (station, parametre, date, fraction analysee).",
        "Selection de la valeur retenue : moyenne ponderee par la qualite analytique.",
        "Conversion automatique des unites vers une unite cible par parametre.",
        "Aggregation mensuelle pour homogeneiser des series journalieres et trimestrielles.",
    ], size=13)
    # metric boxes
    add_metric_box(s, Inches(0.5), Inches(5.9), Inches(3.0), Inches(1.4),
                   "17 Go", "donnees brutes initiales", color=RED)
    add_metric_box(s, Inches(3.7), Inches(5.9), Inches(3.0), Inches(1.4),
                   "287 Mo", "apres compression", color=ORANGE)
    add_metric_box(s, Inches(6.9), Inches(5.9), Inches(3.0), Inches(1.4),
                   "-98 %", "reduction de volume", color=GREEN)
    add_metric_box(s, Inches(10.1), Inches(5.9), Inches(2.7), Inches(1.4),
                   "30 254", "mesures finales", color=ACCENT)

    # ------- SLIDE 15 : FEATURE ENGINEERING -------
    s = new_content_slide(prs, "Feature engineering",
                          "Transformer une serie temporelle en matrice ML", "Partie 2 / 4",
                          page=15, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "~50 variables explicatives generees par mesure", size=15, bold=True, color=ACCENT)
    cats = [
        ("Variables de lag",
         ["lag_1, lag_3, lag_6, lag_12",
          "Valeur du parametre aux mois precedents.",
          "Capte l'inertie naturelle de la serie."], ACCENT),
        ("Moyennes glissantes",
         ["roll_3, roll_6, roll_12",
          "Tendance de fond et lissage du bruit.",
          "Capte la saisonnalite annuelle."], GREEN),
        ("Variables temporelles",
         ["mois (1-12), trimestre, annee",
          "sin/cos du mois (encodage cyclique)",
          "Capte les cycles biologiques."], ORANGE),
        ("Variables meteo",
         ["temp_moy, precip_cum_3m, hum_moy",
          "Anomalies vs normale 30 ans.",
          "Capte les forcages climatiques."], NAVY),
        ("Variables contextuelles",
         ["NDVI, % agricole 1 km, dist_STEP",
          "current_level (niveau pieziometrique)",
          "Capte la pression anthropique."], RED),
        ("Variables stationnelles",
         ["Identifiant station encode",
          "Type de cours d'eau",
          "Capte les specificites locales."], GREY),
    ]
    cw = Inches(4.05)
    ch = Inches(2.2)
    for i, (t, body, col) in enumerate(cats):
        x = Inches(0.5) + (i % 3) * Inches(4.15)
        y = Inches(1.85) + (i // 3) * Inches(2.35)
        add_card(s, x, y, cw, ch, t, body, accent=col)

    # ------- SLIDE 16 : PARTIE 3 - INTRO -------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    add_rect(s, 0, Inches(3.4), SLIDE_W, Inches(0.06), ACCENT)
    add_text(s, Inches(0.5), Inches(2.7), Inches(12), Inches(0.7),
             "PARTIE 3", size=20, color=LIGHT, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(3.6), Inches(12), Inches(1.0),
             "Modeles de Machine Learning",
             size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.7), Inches(12), Inches(0.5),
             "Cinq modeles, une selection objective, une mesure de confiance",
             size=18, color=LIGHT, align=PP_ALIGN.CENTER)
    slide_footer(s, 16, TOTAL)

    # ------- SLIDE 17 : STRATEGIE MULTI-MODELES -------
    s = new_content_slide(prs, "Strategie multi-modeles",
                          "Pourquoi 5 algorithmes plutot qu'un seul ?", "Partie 3 / 4",
                          page=17, total=TOTAL)
    add_bullets(s, Inches(0.5), Inches(1.4), Inches(12), Inches(1.4), [
        "Aucun algorithme n'est universellement meilleur (theoreme No Free Lunch).",
        "Series tres heterogenes : nombre de points par station × parametre varie de 8 a 240.",
        "Combiner modeles globaux (apprennent sur toutes les stations) et locaux (specifiques).",
    ], size=14)
    add_card(s, Inches(0.5), Inches(3.4), Inches(6.1), Inches(3.3),
             "3 modeles GLOBAUX (gradient boosting / bagging)",
             [
                 "LightGBM, XGBoost, RandomForest.",
                 "Entraines sur l'ensemble des stations a la fois.",
                 "Apprennent a partir des features stationnelles.",
                 "Avantage : robustes meme avec peu de donnees",
                 "par station, mutualisation de l'information.",
             ], accent=ACCENT)
    add_card(s, Inches(6.7), Inches(3.4), Inches(6.1), Inches(3.3),
             "2 modeles LOCAUX (series temporelles pures)",
             [
                 "Prophet (Facebook/Meta) et SARIMA.",
                 "Entraines independamment sur chaque",
                 "couple (station, parametre).",
                 "Avantage : capturent finement la saisonnalite",
                 "et la tendance propres a une serie.",
             ], accent=GREEN)

    # ------- SLIDE 18 : LIGHTGBM -------
    s = new_content_slide(prs, "Modele 1 - LightGBM",
                          "Light Gradient Boosting Machine (Microsoft, 2017)", "Partie 3 / 4",
                          page=18, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Principe",
             [
                 "Gradient boosting d'arbres de decision.",
                 "Croissance leaf-wise (par feuille la plus prometteuse)",
                 "au lieu de level-wise.",
                 "Histogrammes pre-calcules : tres rapide.",
                 "GOSS et EFB pour reduire la complexite.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pourquoi ce modele ?",
             [
                 "Excellent sur donnees tabulaires structurees.",
                 "Gere nativement les valeurs manquantes.",
                 "Performant meme avec >50 features.",
                 "Vitesse d'entrainement : seconde par modele.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Hyperparametres VisEauOise", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4), [
        "n_estimators=300, learning_rate=0.05, num_leaves=31, max_depth=-1.",
        "min_child_samples=5 (peu de points par station -> seuil bas).",
        "Objective : regression L2, metric : MAE.",
        "Random state fixe (42) pour reproductibilite totale.",
    ], size=13)

    # ------- SLIDE 19 : XGBOOST -------
    s = new_content_slide(prs, "Modele 2 - XGBoost",
                          "eXtreme Gradient Boosting (Tianqi Chen, 2014)", "Partie 3 / 4",
                          page=19, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Principe",
             [
                 "Gradient boosting d'arbres CART.",
                 "Croissance level-wise (par niveau).",
                 "Regularisation L1 + L2 sur les feuilles.",
                 "Optimisation second ordre (gradient + hessien).",
                 "Tres robuste contre l'overfitting.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pourquoi ce modele ?",
             [
                 "Reference industrielle, gagnant de nombreux Kaggle.",
                 "Comportement complementaire a LightGBM",
                 "(sensibilite differente aux outliers).",
                 "Permet une comparaison croisee sur le boosting.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Hyperparametres VisEauOise", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4), [
        "n_estimators=300, learning_rate=0.05, max_depth=6.",
        "subsample=0.85, colsample_bytree=0.85 (reduction de variance).",
        "tree_method='hist' (equivalent rapide a LightGBM).",
        "early_stopping_rounds=20 sur le pli de validation interne.",
    ], size=13)

    # ------- SLIDE 20 : RANDOMFOREST -------
    s = new_content_slide(prs, "Modele 3 - RandomForest",
                          "Foret aleatoire (Breiman, 2001)", "Partie 3 / 4",
                          page=20, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Principe",
             [
                 "Bagging : moyenne de N arbres entraines",
                 "sur des echantillons bootstrap.",
                 "Sous-echantillonnage des features a chaque split.",
                 "Decorrelation des arbres -> faible variance.",
                 "Pas de boosting : chaque arbre est independant.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pourquoi ce modele ?",
             [
                 "Reference historique et tres stable.",
                 "Performant sans tuning aggressif.",
                 "Gere bien le bruit et les non-linearites simples.",
                 "Sert de baseline 'lente mais sure' face au boosting.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Resultat empirique sur VisEauOise", size=15, bold=True, color=ACCENT)
    add_text(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4),
             "Sur les 1119 modeles entraines, RandomForest s'avere etre le meilleur dans 462 cas (41 %), "
             "principalement sur les series courtes ou bruitees ou le boosting tend a sur-apprendre.",
             size=13, color=DARK)

    # ------- SLIDE 21 : PROPHET -------
    s = new_content_slide(prs, "Modele 4 - Prophet",
                          "Modele additif decomposable (Meta, 2017)", "Partie 3 / 4",
                          page=21, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Principe",
             [
                 "y(t) = g(t) + s(t) + h(t) + epsilon",
                 "g(t) : tendance (lineaire ou logistique).",
                 "s(t) : saisonnalites Fourier (annuelle, mensuelle).",
                 "h(t) : effets d'evenements (non utilise ici).",
                 "Estimation bayesienne via Stan.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pourquoi ce modele ?",
             [
                 "Concu pour les series 'business' avec saisonnalite forte",
                 "et donnees manquantes - exactement notre cas.",
                 "Fournit naturellement des intervalles de confiance",
                 "(bornes basse et haute).",
                 "Robuste sans tuning expert.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Resultat empirique sur VisEauOise", size=15, bold=True, color=ACCENT)
    add_text(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4),
             "Meilleur modele dans 312 cas (28 %). Domine logiquement sur les series longues a forte saisonnalite "
             "(nitrates, oxygene, conductivite) ou il capture finement le cycle annuel.",
             size=13, color=DARK)

    # ------- SLIDE 22 : SARIMA -------
    s = new_content_slide(prs, "Modele 5 - SARIMA",
                          "Seasonal AutoRegressive Integrated Moving Average", "Partie 3 / 4",
                          page=22, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Principe",
             [
                 "Modele econometrique classique (Box-Jenkins).",
                 "Composantes : AR(p), I(d), MA(q) + saisonnalite",
                 "(P, D, Q, s).",
                 "Estimation par maximum de vraisemblance.",
                 "Suppose une serie stationnaire (apres differenciation).",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pourquoi ce modele ?",
             [
                 "Reference scientifique en hydrologie / climatologie.",
                 "Excellent benchmark pour la qualite des modeles ML.",
                 "Bonne interpretabilite statistique.",
                 "Permet de valider la plus-value du ML moderne.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Implementation et limites", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4), [
        "Implementation : statsmodels.tsa.statespace.SARIMAX.",
        "Ordre choisi : (1,1,1)(1,1,1,12) - jeu de parametres standard pour series mensuelles.",
        "Retire automatiquement si la serie est trop courte (<24 points) ou non convergente.",
        "Resultat : peu retenu comme meilleur modele, mais sert de garde-fou (sanity check).",
    ], size=13)

    # ------- SLIDE 23 : VALIDATION WALK-FORWARD -------
    s = new_content_slide(prs, "Validation - Backtest walk-forward",
                          "Une evaluation honnete pour les series temporelles", "Partie 3 / 4",
                          page=23, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "Principe", size=15, bold=True, color=ACCENT)
    add_text(s, Inches(0.7), Inches(1.7), Inches(12), Inches(0.7),
             "Contrairement a une cross-validation classique (random split), le walk-forward respecte "
             "l'ordre temporel : on entraine sur le passe, on teste sur le futur.",
             size=13, color=DARK)
    # Schema des plis
    y0 = Inches(2.6)
    add_text(s, Inches(0.5), y0, Inches(12), Inches(0.4),
             "Schema 3 plis temporels", size=14, bold=True, color=NAVY)
    folds = [("Pli 1", 0.0, 0.40, 0.40, 0.10),
             ("Pli 2", 0.0, 0.50, 0.50, 0.10),
             ("Pli 3", 0.0, 0.60, 0.60, 0.10)]
    fold_y = Inches(3.0)
    for name, a, b, train_end, test_end in folds:
        add_text(s, Inches(0.5), fold_y, Inches(0.7), Inches(0.4), name, size=12, color=DARK)
        bar_x0 = Inches(1.4)
        bar_w = Inches(10.5)
        # train (bleu) puis test (orange)
        train_pct = train_end - a
        test_pct = test_end - train_end
        add_rect(s, bar_x0, fold_y, Emu(int(bar_w * train_pct)), Inches(0.35), ACCENT)
        add_rect(s, bar_x0 + Emu(int(bar_w * train_pct)), fold_y, Emu(int(bar_w * test_pct)), Inches(0.35), ORANGE)
        fold_y += Inches(0.55)
    add_text(s, Inches(1.4), fold_y + Inches(0.05), Inches(2), Inches(0.3),
             "Bleu = train", size=11, color=ACCENT)
    add_text(s, Inches(3.4), fold_y + Inches(0.05), Inches(2), Inches(0.3),
             "Orange = test", size=11, color=ORANGE)
    # Metriques
    add_text(s, Inches(0.5), Inches(5.7), Inches(12), Inches(0.4),
             "Metrique d'evaluation", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(6.1), Inches(12), Inches(1.0), [
        "MAE (Mean Absolute Error) : moyenne des erreurs absolues sur les 3 plis.",
        "Pourquoi MAE ? Robuste aux outliers, interpretable dans l'unite du parametre.",
    ], size=12)

    # ------- SLIDE 24 : SELECTION + RESULTATS -------
    s = new_content_slide(prs, "Selection du meilleur modele & resultats",
                          "Une selection automatique, station par station, parametre par parametre", "Partie 3 / 4",
                          page=24, total=TOTAL)
    add_text(s, Inches(0.5), Inches(1.3), Inches(12), Inches(0.4),
             "Regle de selection", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(1.7), Inches(12), Inches(1.4), [
        "Pour chaque couple (station, parametre) : MAE backtest sur les 5 modeles.",
        "Choix du modele de plus faible MAE.",
        "Marge de tolerance pour les modeles locaux : on ne les retient que s'ils battent les globaux d'au moins X %.",
    ], size=13)
    add_text(s, Inches(0.5), Inches(3.4), Inches(12), Inches(0.4),
             "1 119 modeles entraines - distribution des meilleurs",
             size=15, bold=True, color=ACCENT)
    # Bar chart manuel
    bars = [
        ("RandomForest", 462, ACCENT),
        ("Prophet",      312, GREEN),
        ("XGBoost",      182, ORANGE),
        ("LightGBM",     163, RED),
    ]
    max_v = max(b[1] for b in bars)
    by = Inches(3.95)
    for name, v, col in bars:
        add_text(s, Inches(0.5), by + Inches(0.05), Inches(2.0), Inches(0.3),
                 name, size=12, color=DARK)
        bar_w = Emu(int(Inches(8.5) * (v / max_v)))
        add_rect(s, Inches(2.6), by, bar_w, Inches(0.35), col)
        pct = v / sum(b[1] for b in bars) * 100
        add_text(s, Inches(2.6) + bar_w + Inches(0.1), by + Inches(0.05), Inches(2.5), Inches(0.3),
                 f"{v}  ({pct:.0f} %)", size=12, bold=True, color=NAVY)
        by += Inches(0.5)
    # Confiance
    add_text(s, Inches(0.5), Inches(6.1), Inches(12), Inches(0.4),
             "Confiance des predictions", size=14, bold=True, color=ACCENT)
    add_text(s, Inches(0.7), Inches(6.5), Inches(12), Inches(0.5),
             "Haute : 388 (35 %)  -  Moyenne : 271 (24 %)  -  Faible : 460 (41 %).  Critere : MAE / valeur moyenne.",
             size=12, color=DARK)

    # ------- SLIDE 25 : PARTIE 4 - INTRO -------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    add_rect(s, 0, Inches(3.4), SLIDE_W, Inches(0.06), ACCENT)
    add_text(s, Inches(0.5), Inches(2.7), Inches(12), Inches(0.7),
             "PARTIE 4", size=20, color=LIGHT, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(3.6), Inches(12), Inches(1.0),
             "Architecture logicielle & dashboard",
             size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.7), Inches(12), Inches(0.5),
             "Configuration centralisee, package installable, visualisation interactive",
             size=18, color=LIGHT, align=PP_ALIGN.CENTER)
    slide_footer(s, 25, TOTAL)

    # ------- SLIDE 26 : CONFIG.YAML + PACKAGE -------
    s = new_content_slide(prs, "Configuration centralisee & package installable",
                          "Aucun chemin code en dur, deploiement en une commande", "Partie 4 / 4",
                          page=26, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.7),
             "config.yaml - source unique de verite",
             [
                 "Sections : paths, api, zone, temporal, meteo,",
                 "ml, parametres, seuils.",
                 "Definit les 32 parametres cibles et les 5 classes",
                 "de qualite (par parametre).",
                 "Charge par viseauoise.config.load_config().",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.7),
             "Package viseauoise/ - structure",
             [
                 "viseauoise.config - chargement YAML.",
                 "viseauoise.acquisition - stations / analyses / meteo.",
                 "viseauoise.master - construction du referentiel.",
                 "viseauoise.compression - dedoublonnage.",
                 "viseauoise.ml - pipeline ML complet.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.3), Inches(12), Inches(0.4),
             "Installation et execution", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.7), Inches(12), Inches(2.4), [
        "Installation : pip install -e .  (lit pyproject.toml conforme PEP 621).",
        "8 entry points CLI : viseauoise-stations, -analyses, -meteo, -master, -master-fix, -master-sig, -compress, -predict.",
        "Tests : pytest tests/  (tests de configuration, schema predictions, scoring qualite).",
        "Backward compatibility : scripts/0X_*.py preserves comme fines entry points pour reproductibilite.",
    ], size=13)

    # ------- SLIDE 27 : DASHBOARD -------
    s = new_content_slide(prs, "Dashboard interactif",
                          "Restitution scientifique et grand public", "Partie 4 / 4",
                          page=27, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.4), Inches(6.1), Inches(2.6),
             "Pages disponibles",
             [
                 "index.html - Vue d'ensemble du Beauvaisis.",
                 "public.html - Interface grand public,",
                 "carte interactive des stations.",
                 "analyse.html - Vue scientifique : graphiques",
                 "par parametre, modele, intervalles.",
                 "methodologie.html - Documentation pedagogique.",
             ])
    add_card(s, Inches(6.7), Inches(1.4), Inches(6.1), Inches(2.6),
             "Choix techniques",
             [
                 "HTML / CSS / JavaScript pur (pas de framework).",
                 "Donnees chargees en JSON statique (predictions.json, 9.6 Mo).",
                 "Graphiques : Chart.js.",
                 "Carte : Leaflet + tuiles OpenStreetMap.",
                 "Hebergeable sur n'importe quel serveur statique.",
             ], accent=GREEN)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(0.4),
             "Fonctionnalites cles", size=15, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.4), [
        "Affichage de la prediction centrale + bornes basse / haute (intervalle de confiance).",
        "Code couleur par classe de qualite, identique a la DCE.",
        "Filtres : station, parametre, horizon (court 6 mois / long 12 mois).",
        "Export CSV des series et des predictions.",
    ], size=13)

    # ------- SLIDE 28 : LIMITES + CONCLUSION -------
    s = new_content_slide(prs, "Limites, perspectives & conclusion",
                          "Bilan et ouverture du projet", "Partie 4 / 4",
                          page=28, total=TOTAL)
    add_card(s, Inches(0.5), Inches(1.3), Inches(6.1), Inches(2.7),
             "Limites identifiees",
             [
                 "41 % des series ont une confiance 'faible'",
                 "(historique court ou tres bruite).",
                 "Pas encore d'integration des debits hydrologiques.",
                 "Pas de prise en compte des evenements ponctuels",
                 "(rejets accidentels, crues exceptionnelles).",
                 "Pas de modele d'ensemble (stacking).",
             ], accent=ORANGE)
    add_card(s, Inches(6.7), Inches(1.3), Inches(6.1), Inches(2.7),
             "Perspectives",
             [
                 "Integrer les chroniques de debit (Hub'Eau hydrometrie).",
                 "Tester un modele d'ensemble pondere par MAE.",
                 "Etendre a d'autres bassins (Aisne, Somme).",
                 "Couplage avec un modele physique (SWAT, MODFLOW).",
                 "Mise en production : refresh mensuel automatise.",
             ], accent=GREEN)
    add_rect(s, Inches(0.5), Inches(4.3), Inches(12.3), Inches(2.6), LIGHT)
    add_rect(s, Inches(0.5), Inches(4.3), Inches(0.12), Inches(2.6), NAVY)
    add_text(s, Inches(0.8), Inches(4.4), Inches(12), Inches(0.5),
             "En resume", size=18, bold=True, color=NAVY)
    add_bullets(s, Inches(0.8), Inches(4.85), Inches(12), Inches(2.0), [
        "VisEauOise demontre qu'il est possible d'industrialiser un pipeline de prediction de la qualite de l'eau",
        "avec des donnees publiques, du Python open-source et 5 modeles ML compares objectivement.",
        "Les resultats (1 119 modeles, 35 % a confiance haute) ouvrent une voie operationnelle pour les agences de l'eau.",
        "Code, documentation et dashboard sont reproductibles : pip install -e . puis viseauoise-predict.",
    ], size=13)

    out = Path(__file__).parent / "presentation_VisEauOise_v2.pptx"
    prs.save(out)
    print(f"OK : {out} ({out.stat().st_size // 1024} Ko, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
