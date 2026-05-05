# Script oral - Soutenance VisEauOise (30 minutes)

> **Objectif** : disposer d'un texte continu, lisible mot a mot, calibre pour 30 minutes au rythme moyen de 150 mots/minute (~4 500 mots).
> **Mode d'emploi** : a memoriser dans les grandes lignes, pas a reciter. Les passages en *italique* sont des conseils de posture / regard / transition.
> **Timing global** : 4 parties + introduction et conclusion. Chaque slide comporte un repere de temps cumule.

---

## Slide 1 - Page de titre - 0:30

**[0:00 - 0:30]**

*[Saluer, regard balaye dans la salle, attendre le silence avant de commencer.]*

Bonjour a toutes et a tous. Je vous remercie d'etre presents pour cette soutenance.

Je vais vous presenter aujourd'hui le projet **VisEauOise**, un outil de prediction de la qualite de l'eau qui s'appuie sur le Machine Learning, et qui couvre l'ensemble du territoire du Beauvaisis.

Ce projet a ete realise dans le cadre du Memoire d'Ingenieur Recherche (MIR) 2024-2025 a UniLaSalle Beauvais, au departement Geosciences et Environnement.

*[Transition naturelle vers le sommaire.]*

---

## Slide 2 - Sommaire - 0:30

**[0:30 - 1:00]**

L'expose va se structurer en quatre grandes parties.

Dans la **premiere partie**, je vais poser le contexte scientifique : pourquoi predire la qualite de l'eau, dans quel cadre reglementaire, et sur quel territoire concretement.

Dans la **deuxieme partie**, j'aborderai l'acquisition et la preparation des donnees - autrement dit la matiere premiere du projet : quatre sources publiques fusionnees en un referentiel unique, et le travail de feature engineering qui a suivi.

La **troisieme partie** sera la plus technique : je vous detaillerai les cinq modeles de Machine Learning que j'ai compares, pourquoi ces cinq-la, et comment je selectionne automatiquement le meilleur pour chaque station.

Enfin, la **quatrieme partie** decrira l'architecture logicielle : la configuration centralisee, le package Python installable, et le dashboard interactif qui restitue les predictions.

Je conclurai par un bilan honnete des limites du projet et les perspectives d'evolution.

---

# PARTIE 1 - CONTEXTE SCIENTIFIQUE & OBJECTIFS

## Slide 3 - Page de transition Partie 1 - 0:15

**[1:00 - 1:15]**

Commencons par le **contexte scientifique**. Pourquoi ce projet existe-t-il, et quelle est sa finalite ?

---

## Slide 4 - Enjeux scientifiques de la qualite de l'eau - 1:30

**[1:15 - 2:45]**

Je veux d'abord rappeler quelques chiffres qui posent la gravite de l'enjeu.

D'apres l'OMS, en 2023, **2,2 milliards de personnes** dans le monde n'ont pas acces a une eau potable geree de maniere securisee. C'est pres d'un quart de la population mondiale.

A l'echelle europeenne, la situation reste preoccupante : **60 % des masses d'eau de surface** n'atteignent pas le bon etat ecologique vise par la Directive Cadre sur l'Eau, alors meme que cette directive est entree en vigueur il y a plus de vingt ans.

Et lorsqu'on regarde les causes, on retrouve toujours les memes pressions : les **nitrates** issus des engrais agricoles, les **pesticides** des grandes cultures, et les **metaux lourds** d'origine industrielle.

C'est pour repondre a ces enjeux que le legislateur europeen a mis en place un cadre reglementaire structurant, dont la piece maitresse est la **DCE 2000/60/CE**, la Directive Cadre sur l'Eau. Elle fixe un objectif clair : atteindre le bon etat chimique et ecologique des masses d'eau, et elle impose une grille de classification en **cinq classes de qualite** : Excellente, Bonne, Moyenne, Mauvaise, Critique. C'est cette grille qui sert de boussole a VisEauOise.

A cote de la DCE, plusieurs reglementations connexes encadrent des aspects specifiques : la **Directive Nitrates** de 1991 pour les pollutions agricoles, la **Directive Eaux Residuaires Urbaines**, le **reglement REACH** sur les substances chimiques, et au niveau national le plan **Ecophyto II+** sur les pesticides.

Toutes ces reglementations partagent un point commun : elles imposent un **monitoring** dense et regulier, mais elles ne disent rien de la **prediction**. C'est precisement l'angle mort que VisEauOise vise a combler.

---

## Slide 5 - 5 classes de qualite, 32 parametres - 1:30

**[2:45 - 4:15]**

Concretement, qu'est-ce que cela donne dans VisEauOise ?

D'abord, j'ai repris la **grille des cinq classes de qualite** : Excellente en vert, Bonne en vert clair, Moyenne en jaune, Mauvaise en orange, et Critique en rouge. Ce code couleur est rigoureusement le meme que celui des agences de l'eau, ce qui rend les resultats immediatement lisibles par un utilisateur familier de la DCE.

Ensuite, j'ai selectionne **32 parametres physico-chimiques** parmi les centaines disponibles dans Hub'Eau. Ces 32 parametres sont organises en quatre categories :

- **Onze parametres physico-chimiques** generaux : pH, conductivite, oxygene dissous, turbidite, matieres en suspension, temperature, mais aussi la DBO5, la DCO et le carbone organique, qui sont des indicateurs cles de la pollution organique.
- **Six nutriments** : nitrates, nitrites, ammonium, phosphates, ortho-phosphates et azote Kjeldahl. Ce sont les principaux marqueurs de la pression agricole.
- **Huit metaux lourds** : plomb, cadmium, mercure, arsenic, chrome, cuivre, nickel et zinc. Des polluants prioritaires au sens de la DCE.
- Et **sept pesticides** parmi les plus surveilles : atrazine, glyphosate, AMPA - qui est le metabolite du glyphosate -, metolachlore, isoproturon, diuron et simazine.

Pour chaque parametre, les **seuils des cinq classes** sont stockes dans un fichier de configuration unique, ce qui permet de les modifier sans toucher au code. La source de ces seuils est essentiellement le SEQ-Eau et les arretes ministeriels d'application de la DCE.

---

## Slide 6 - Le territoire du Beauvaisis - 1:15

**[4:15 - 5:30]**

Pourquoi avoir choisi le Beauvaisis ? Pour quatre raisons concretes.

**Geographiquement**, j'ai centre l'analyse sur Beauvais, aux coordonnees approximatives 49,43 degres Nord et 2,08 degres Est, avec un rayon de 40 kilometres. Ce perimetre couvre l'integralite du bassin versant local et capture les vallees de l'Oise, du Therain et de l'Avelon.

**Geologiquement**, le sous-sol est domine par la **craie senonienne**, qui constitue l'aquifere principal alimentant en eau potable toute la region. Cet aquifere a une caracteristique cle : il est tres **vulnerable** car les infiltrations y sont rapides, ce qui signifie qu'un polluant epandu en surface peut atteindre la nappe en quelques mois seulement.

Sur le plan des **pressions anthropiques**, le territoire concentre tous les facteurs problematiques : agriculture intensive de cereales et de betterave a sucre, industrie agro-alimentaire et papetiere, urbanisation forte autour des axes A16 et N31, et dix-huit stations d'epuration recensees sur la zone.

Et enfin, ce qui a ete decisif pour moi : la **disponibilite des donnees**. Hub'Eau referencait, au lancement du projet, **143 stations** de mesure dans ce perimetre, avec des chroniques remontant pour certaines a plus de vingt ans. C'est une densite suffisante pour faire du Machine Learning serieux, sans avoir a faire de l'extrapolation hasardeuse.

---

## Slide 7 - Objectifs scientifiques du projet - 1:00

**[5:30 - 6:30]**

A partir de ce contexte, j'ai fixe au projet quatre objectifs scientifiques clairs.

Le **premier**, c'est la **centralisation** : agreger quatre sources publiques tres heterogenes en un referentiel unique, le fichier `master_table.csv`, qui couvre vingt ans d'historique et trente-deux parametres.

Le **deuxieme**, c'est la **modelisation** : predire l'evolution mensuelle de chaque parametre a court terme - six mois - et a long terme - douze mois -, en comparant plusieurs familles d'algorithmes.

Le **troisieme**, c'est la **validation** : pas de modele sans evaluation rigoureuse. J'ai mis en place un backtest walk-forward a trois plis qui simule les conditions reelles de prediction, et chaque prediction est accompagnee d'un **indicateur de confiance** explicite.

Le **quatrieme**, enfin, c'est la **diffusion** : un dashboard HTML interactif accessible au public, et tout le code en open-source pour que n'importe quel chercheur puisse reproduire et etendre le travail.

*[Transition vers la deuxieme partie : "Voyons maintenant comment ces donnees sont collectees et preparees."]*

---

# PARTIE 2 - ACQUISITION & PREPARATION DES DONNEES

## Slide 8 - Page de transition Partie 2 - 0:15

**[6:30 - 6:45]**

Passons maintenant a la **deuxieme partie** : l'acquisition et la preparation des donnees. C'est la base de tout le projet, et c'est probablement la partie qui m'a demande le plus de temps.

---

## Slide 9 - Une chaine d'acquisition multi-sources - 1:30

**[6:45 - 8:15]**

Le defi initial etait simple a formuler mais complexe a resoudre : aucune source unique ne fournit toutes les variables dont on a besoin pour predire la qualite de l'eau. J'ai donc construit une **chaine d'acquisition multi-sources** qui mobilise quatre fournisseurs de donnees publics.

La premiere source, c'est **Hub'Eau**, l'API officielle d'Eaufrance. Elle me fournit les mesures de qualite des eaux de surface : 143 stations, 20 ans d'historique. C'est la colonne vertebrale du projet.

La deuxieme source, c'est **Open-Meteo**, une API meteo libre. Elle me fournit les donnees climatiques horaires - temperature, precipitations, vent, humidite - que j'agrege ensuite mensuellement.

La troisieme source, c'est **ADES**, la banque BRGM des eaux souterraines. Elle me donne les niveaux pieziometriques de l'aquifere de la craie. C'est important parce que ces niveaux conditionnent directement la recharge des rivieres et donc les transferts de polluants.

La quatrieme source, ce sont les **donnees SIG** issues d'ArcGIS Pro : images satellite Sentinel-2 pour calculer les indices de vegetation NDVI, base Copernicus CLC pour l'occupation du sol, et les couches BD Carthage pour le reseau hydrographique.

Toutes ces sources convergent vers un fichier unique, le `master_table.csv`, ou une ligne represente une mesure enrichie : la mesure brute, plus l'ensemble des variables contextuelles. Au total, environ 30 000 mesures et une cinquantaine de variables explicatives par ligne.

---

## Slide 10 - Source 1 - Hub'Eau - 1:00

**[8:15 - 9:15]**

Zoomons un instant sur **Hub'Eau**, qui est la source principale.

Techniquement, c'est une **API REST publique** maintenue par l'Office Francais de la Biodiversite. J'utilise deux endpoints : `/qualite_rivieres/stations` pour lister les stations de la zone, et `/qualite_rivieres/analyse_pc` pour recuperer les analyses physico-chimiques.

L'API permet des filtres geographiques - latitude, longitude, rayon - et temporels, ce qui est parfaitement adapte a mon perimetre. La pagination est de type cursor-based, et le format de sortie est du JSON standard.

Concretement, j'ai recupere **143 stations** dans un rayon de 40 km autour de Beauvais, avec un historique allant de 2006 a 2026, soit 20 annees pleines. J'ai filtre les analyses sur les 32 parametres prealablement selectionnes, et toutes les valeurs sont normalisees dans une unite cible par parametre.

Ce qui m'a demande le plus de travail, c'est la **strategie d'acquisition** : Hub'Eau a une limite dure de 20 000 lignes par requete, j'ai donc decoupe les requetes en fenetres temporelles glissantes, avec une logique de **reprise sur erreur** par retry exponentiel et une journalisation systematique de chaque code HTTP. Toutes les donnees brutes sont stockees en CSV horodate dans `data/raw/`, ce qui garantit une **tracabilite totale**.

---

## Slide 11 - Source 2 - Open-Meteo - 1:00

**[9:15 - 10:15]**

Pourquoi enrichir avec la meteo ? Parce que la qualite de l'eau de surface depend tres fortement des **conditions climatiques**. Une forte pluie va lessiver les sols et amener un pic de nitrates ou de pesticides. Une periode chaude et seche va concentrer les polluants par evaporation. Une vague de froid va ralentir la biodegradation. Bref, ignorer la meteo, c'est se priver d'un signal predictif majeur.

Concretement, je collecte cinq variables horaires via Open-Meteo : la **temperature de l'air**, les **precipitations cumulees**, l'**humidite relative**, la **vitesse du vent** et le **rayonnement solaire**.

Ces donnees horaires sont ensuite agregees a l'echelle mensuelle, ce qui correspond a la frequence de mes mesures de qualite. J'ajoute egalement des **cumuls glissants** sur 3, 6 et 12 mois pour capturer la memoire hydrologique du systeme, et des **anomalies** par rapport a la normale climatique trentenaire pour mettre en evidence les annees atypiques.

Pourquoi Open-Meteo plutot qu'une autre API ? D'abord parce que c'est **gratuit et sans cle d'authentification**. Ensuite parce que les donnees integrent les modeles ECMWF et Meteo France a une resolution de 11 km. Et enfin parce qu'Open-Meteo couvre a la fois l'historique depuis 1940 et les previsions a 16 jours, ce qui ouvre la porte a une integration meteo en temps reel pour la prediction operationnelle.

---

## Slide 12 - Sources 3 & 4 - ADES & SIG - 1:00

**[10:15 - 11:15]**

Les deux dernieres sources apportent un **contexte hydrogeologique et spatial** indispensable.

**ADES**, c'est la banque nationale d'Acces aux Donnees sur les Eaux Souterraines, geree par le BRGM. J'y recupere les niveaux pieziometriques de l'aquifere de la craie, qui est l'aquifere principal du Beauvaisis. Pourquoi est-ce utile ? Parce que ce niveau est un **indicateur indirect de la recharge** : quand la nappe monte, c'est que la pluie a infiltre, et donc que les polluants epandus en surface peuvent etre en train de migrer vers les rivieres. C'est une variable predictive precieuse, integree sous le nom `current_level` dans mes features.

Pour le **volet SIG**, j'utilise ArcGIS Pro pour combiner trois ressources : les **images Sentinel-2** pour calculer les indices NDVI et NDWI mensuels - qui mesurent respectivement l'activite vegetale et la presence d'eau -, la base **Copernicus CLC** pour identifier l'occupation du sol autour de chaque station - cultures, foret, urbain, eau libre -, et les couches **BD Carthage** pour positionner precisement le reseau hydrographique et les stations d'epuration.

L'integration se fait par **jointure spatiale** dans le script `04c_master_sig.py` : pour chaque station Hub'Eau, je calcule le pourcentage de surface agricole dans un rayon d'un kilometre, le NDVI moyen, la distance a la STEP la plus proche. Cela me donne **une cinquantaine de variables** par mesure, contre la dizaine que fournit Hub'Eau seul.

---

## Slide 13 - Pipeline d'acquisition - 1:00

**[11:15 - 12:15]**

L'ensemble de cette chaine est structure en **six etapes modulaires**, chacune correspondant a un module Python dedie.

L'**etape 01** liste les stations Hub'Eau sur la zone definie par la configuration.
L'**etape 02** telecharge les analyses physico-chimiques pour ces stations.
L'**etape 03** recupere les donnees Open-Meteo et les agrege au pas mensuel.
L'**etape 04** fusionne tout pour construire le `master_table` initial, applique les corrections necessaires - notamment les fautes de frappe sur les unites - et realise la jointure SIG.
L'**etape 05** procede a la compression : dedoublonnage, normalisation des unites, agregation mensuelle finale.
Et l'**etape 06**, c'est le pipeline de Machine Learning, qui entraine, valide et exporte les predictions au format JSON.

Trois principes architecturaux ont guide cette structure. Premierement : **une etape egale un module Python**, **idempotent** - on peut le relancer autant de fois qu'on veut sans casser quoi que ce soit -, et **journalise** dans `logs/`. Deuxiemement : **une configuration centralisee** dans `config.yaml`, sans aucun chemin code en dur. Troisiemement : un **package Python installable** avec `pip install -e .`, qui expose huit entry points en ligne de commande - j'y reviendrai dans la quatrieme partie.

---

## Slide 14 - Compression et nettoyage - 1:15

**[12:15 - 13:30]**

Un mot maintenant sur la **compression**, parce que c'est une etape souvent sous-estimee mais qui a ete decisive dans ce projet.

Le probleme initial etait massif. Hub'Eau renvoie des **doublons systematiques** : pour une meme date et une meme station, on peut avoir plusieurs analyses faites par des laboratoires differents, sur des fractions analytiques differentes - eau brute, eau filtree, sediment -, avec des unites parfois differentes. Resultat : un volume brut cumule de **17 gigaoctets** sur 20 ans, completement illisible et redondant.

Ma strategie de compression, qui est implementee dans le script 05, repose sur quatre regles simples.

D'abord, je definis une **cle de dedoublonnage** : station, parametre, date, fraction analysee. Deux lignes avec la meme cle sont considerees comme des doublons.

Ensuite, je selectionne la valeur retenue par une **moyenne ponderee** par la qualite analytique declaree, ce qui privilegie les laboratoires les plus fiables.

Puis je convertis automatiquement toutes les unites vers une **unite cible** par parametre, par exemple les nitrates en milligrammes par litre.

Enfin, j'agrege au pas mensuel pour homogeneiser des series qui peuvent etre journalieres pour certaines stations et trimestrielles pour d'autres.

Le resultat est spectaculaire : on passe de **17 Go** a **287 Mo**, soit une reduction de 98 % du volume, et on aboutit a un jeu propre de **30 254 mesures** sur 1 119 combinaisons station-parametre.

---

## Slide 15 - Feature engineering - 1:15

**[13:30 - 14:45]**

Une fois les donnees propres, il faut les transformer en matrice exploitable par les algorithmes de Machine Learning. C'est l'etape de **feature engineering**, qui genere environ **50 variables explicatives** par mesure, organisees en six familles.

Les **variables de lag** : ce sont les valeurs du parametre aux mois precedents - 1, 3, 6 et 12 mois. Elles capturent l'**inertie naturelle** de la serie : la qualite de l'eau ce mois-ci ressemble fortement a celle du mois dernier.

Les **moyennes glissantes** sur 3, 6 et 12 mois capturent la **tendance de fond** et lissent le bruit aleatoire. La moyenne sur 12 mois capture en particulier la saisonnalite annuelle complete.

Les **variables temporelles** : mois, trimestre, annee, ainsi qu'un encodage cyclique en sinus et cosinus du mois. Cet encodage est important parce qu'il dit a l'algorithme que decembre et janvier sont proches, ce qu'un encodage numerique brut ne peut pas exprimer.

Les **variables meteo** : temperature moyenne, cumul des precipitations sur 3 mois, humidite moyenne, et anomalies par rapport a la normale 30 ans. Elles capturent les **forcages climatiques**.

Les **variables contextuelles** : NDVI, pourcentage de surface agricole dans un rayon d'un kilometre, distance a la STEP la plus proche, et le `current_level` qui correspond au niveau pieziometrique de l'aquifere. Elles capturent la **pression anthropique et hydrogeologique**.

Et enfin les **variables stationnelles** : un identifiant encode de la station, le type de cours d'eau. Elles capturent les **specificites locales** que les variables generales ne peuvent pas exprimer.

*[Transition : "Avec cette matrice prete a l'emploi, je peux maintenant entrer dans le coeur du sujet : le Machine Learning."]*

---

# PARTIE 3 - MODELES DE MACHINE LEARNING

## Slide 16 - Page de transition Partie 3 - 0:15

**[14:45 - 15:00]**

Nous arrivons au **coeur technique** du projet : les modeles de Machine Learning. Cinq algorithmes, une selection objective, et une mesure de confiance. C'est la partie la plus dense de l'expose.

---

## Slide 17 - Strategie multi-modeles - 1:00

**[15:00 - 16:00]**

Pourquoi avoir choisi cinq modeles plutot qu'un seul ?

D'abord pour une raison theorique. Le **theoreme du No Free Lunch** etabli par Wolpert dans les annees 90 dit, en substance, qu'aucun algorithme d'apprentissage n'est universellement meilleur sur l'ensemble des problemes possibles. La performance d'un algorithme depend du jeu de donnees. Donc, en pratique, comparer plusieurs algorithmes est la seule maniere honnete de selectionner le meilleur.

Ensuite pour une raison empirique liee a mes donnees. Les series temporelles que je dois predire sont **tres heterogenes** : pour certaines stations × parametres j'ai 240 points - 20 ans de mesures mensuelles -, pour d'autres je n'en ai que 8. Aucun modele unique n'est performant sur l'ensemble de ce spectre.

J'ai donc combine deux familles complementaires.

D'un cote, **trois modeles globaux** : LightGBM, XGBoost et RandomForest. Ils sont entraines sur l'ensemble des stations en meme temps, en utilisant les variables stationnelles comme feature. L'interet, c'est qu'ils **mutualisent l'information** : meme une station qui a peu de donnees beneficie de l'apprentissage realise sur les autres stations.

De l'autre, **deux modeles locaux** : Prophet et SARIMA. Eux sont entraines independamment sur chaque couple station-parametre. L'interet, c'est qu'ils **capturent finement la saisonnalite** et la tendance specifiques a une serie donnee, ce que les modeles globaux peinent parfois a faire quand une station a un comportement atypique.

---

## Slide 18 - Modele 1 - LightGBM - 1:15

**[16:00 - 17:15]**

Premier modele : **LightGBM**, pour Light Gradient Boosting Machine, developpe par Microsoft en 2017.

C'est un algorithme de **gradient boosting** : on entraine sequentiellement un grand nombre d'arbres de decision peu profonds, ou chaque nouvel arbre corrige les erreurs des precedents. La specificite de LightGBM, c'est qu'il fait croitre les arbres **leaf-wise** - c'est-a-dire en developpant a chaque iteration la feuille la plus prometteuse - alors que la plupart des implementations classiques font du level-wise. Cela donne des arbres plus desequilibres mais plus expressifs.

Trois optimisations le rendent particulierement rapide : l'utilisation d'**histogrammes pre-calcules** pour discretiser les variables continues, le **GOSS** - Gradient-based One-Side Sampling - qui sous-echantillonne les exemples a faible gradient, et l'**EFB** - Exclusive Feature Bundling - qui fusionne les features mutuellement exclusives.

Pourquoi LightGBM ? Pour quatre raisons.

D'abord parce qu'il est **excellent sur donnees tabulaires structurees** comme les miennes. Ensuite parce qu'il **gere nativement les valeurs manquantes**, ce qui m'evite d'imputer artificiellement quand une mesure est absente. Troisiemement parce qu'il reste **performant meme avec une cinquantaine de features**. Et enfin pour sa **vitesse** : un modele s'entraine en quelques secondes, ce qui est crucial quand on en entraine plus d'un millier.

Les hyperparametres retenus : 300 arbres, learning rate 0,05, 31 feuilles maximales, et un seuil de **5 echantillons minimum par feuille** - bas pour s'adapter aux series courtes. La metrique d'optimisation est la **MAE**.

---

## Slide 19 - Modele 2 - XGBoost - 1:00

**[17:15 - 18:15]**

Deuxieme modele : **XGBoost**, pour eXtreme Gradient Boosting, developpe par Tianqi Chen en 2014.

Le principe general est le meme que LightGBM - du gradient boosting d'arbres -, mais avec plusieurs differences techniques importantes. La croissance des arbres est **level-wise**, c'est-a-dire niveau par niveau, ce qui produit des arbres plus equilibres. Surtout, XGBoost integre une **regularisation L1 et L2** explicite sur les feuilles, ce qui le rend particulierement robuste contre l'overfitting. Et il utilise une **optimisation du second ordre**, en exploitant a la fois le gradient et le hessien de la fonction de cout.

Pourquoi XGBoost en plus de LightGBM ? Parce que ce sont deux **implementations differentes du gradient boosting**, et donc qu'elles ne reagissent pas exactement de la meme maniere aux outliers ou aux series tres bruitees. Avoir les deux dans le pool de comparaison permet de capter le meilleur des deux mondes selon le cas. C'est aussi la **reference industrielle** du domaine, gagnante d'un grand nombre de competitions Kaggle, donc un modele incontournable a tester.

Hyperparametres : 300 estimateurs, learning rate 0,05, profondeur maximale 6, sous-echantillonnage 85 % des lignes et 85 % des colonnes par arbre - pour reduire la variance -, methode `hist` pour la rapidite, et **early stopping** apres 20 rounds sans amelioration.

---

## Slide 20 - Modele 3 - RandomForest - 1:00

**[18:15 - 19:15]**

Troisieme modele : la **foret aleatoire**, ou RandomForest, formalisee par Leo Breiman en 2001.

C'est un algorithme de **bagging** : on entraine N arbres de decision **independamment** sur des echantillons bootstrap du jeu de donnees, et la prediction finale est la moyenne des predictions individuelles. A chaque split d'un arbre, on ne considere qu'un sous-ensemble aleatoire des features, ce qui **decorrele** les arbres entre eux et reduit la variance globale du modele.

C'est un algorithme fondamentalement different du boosting : pas de correction sequentielle des erreurs, juste une moyenne d'arbres independants.

Pourquoi RandomForest ? Trois raisons.

D'abord, c'est la **reference historique** du Machine Learning sur donnees tabulaires, et il est extremement **stable** : meme sans tuning aggressif, il donne des resultats raisonnables.

Ensuite, il **gere bien le bruit** et les non-linearites simples sans sur-apprendre.

Enfin, il sert de **baseline solide** pour evaluer la plus-value reelle des modeles de boosting plus sophistiques.

Et de fait, le resultat empirique est interessant : sur les 1 119 modeles entraines, **RandomForest est le meilleur dans 462 cas, soit 41 %**. C'est lui le grand gagnant. Pourquoi ? Parce qu'il est le plus **robuste sur les series courtes ou bruitees**, ou le boosting tend a sur-apprendre les particularites du jeu d'entrainement et generalise moins bien.

---

## Slide 21 - Modele 4 - Prophet - 1:00

**[19:15 - 20:15]**

Quatrieme modele : **Prophet**, developpe par l'equipe Data Science de Facebook - aujourd'hui Meta - et publie en 2017.

C'est un modele tres different des trois precedents. Plutot qu'un ensemble d'arbres, c'est un **modele additif decomposable** : la valeur predite est la somme de quatre composantes - une **tendance** g(t), une **saisonnalite** s(t), des **effets d'evenements** h(t), et un terme d'erreur. La tendance peut etre lineaire ou logistique avec saturation, la saisonnalite est modelisee par des **series de Fourier** annuelles et mensuelles, et l'estimation se fait par **inference bayesienne via Stan**.

Pourquoi Prophet ? Parce qu'il a ete concu **specifiquement pour les series temporelles "business"** caracterisees par une saisonnalite forte et des donnees manquantes - ce qui correspond presque mot pour mot a ce que je dois traiter. Il est **robuste sans tuning expert**, il fournit naturellement des **intervalles de confiance** - bornes basse et haute, qu'on retrouve sur le dashboard -, et il gere de maniere transparente les valeurs manquantes ainsi que les changements de regime dans la tendance.

Resultat empirique : Prophet est le meilleur modele dans **312 cas, soit 28 %** des combinaisons station × parametre. Il domine logiquement sur les **series longues a forte saisonnalite annuelle**, typiquement les nitrates, l'oxygene dissous et la conductivite, ou il capture finement le cycle ete-hiver lie aux apports agricoles et a l'oxygenation thermique.

---

## Slide 22 - Modele 5 - SARIMA - 1:00

**[20:15 - 21:15]**

Cinquieme et dernier modele : **SARIMA**, pour Seasonal AutoRegressive Integrated Moving Average. C'est un modele econometrique classique, dans la lignee de la methodologie **Box-Jenkins** developpee dans les annees 70.

Sa structure est definie par sept parametres : **p, d, q** pour la composante non saisonniere - autoregressive, integration, moyenne mobile - et **P, D, Q, s** pour la composante saisonniere. L'estimation se fait par **maximum de vraisemblance**, et le modele suppose une serie stationnaire apres differenciation.

Pourquoi SARIMA ? Pour trois raisons.

D'abord parce qu'il est la **reference scientifique** historique en hydrologie et en climatologie. Tous les manuels le citent, et il est attendu qu'un projet serieux le compare aux methodes plus modernes.

Ensuite parce qu'il fournit un **excellent benchmark** : si un modele de Machine Learning sophistique ne bat pas SARIMA, c'est qu'il y a un probleme.

Enfin parce qu'il offre une **bonne interpretabilite statistique** - les coefficients ont un sens econometrique direct.

Implementation : `statsmodels.tsa.statespace.SARIMAX`, avec un ordre standard pour series mensuelles : (1,1,1)(1,1,1,12). Je le retire automatiquement si la serie est trop courte - moins de 24 points - ou si l'estimation ne converge pas.

Resultat : SARIMA n'est presque jamais selectionne comme meilleur modele dans VisEauOise. Mais ce n'est pas un echec : il joue le role de **garde-fou**. Tant qu'il existe au moins un modele qui le bat, je sais que les modeles modernes apportent une vraie valeur ajoutee.

---

## Slide 23 - Validation - Backtest walk-forward - 1:15

**[21:15 - 22:30]**

Tous ces modeles doivent etre evalues de maniere honnete. Et pour des series temporelles, c'est un sujet delicat.

La **cross-validation classique** par random split est inadaptee : elle utiliserait des points du futur pour predire le passe, ce qui n'a aucun sens en condition reelle. J'ai donc utilise un **backtest walk-forward** a trois plis.

Le principe est simple : pour chaque pli, on **entraine sur le passe** et on **teste sur le futur immediat**. Le pli 1 entraine sur les premiers 40 % de la serie et teste sur les 10 % suivants. Le pli 2 entraine sur les 50 % premiers et teste sur les 10 % suivants. Le pli 3 entraine sur les 60 % premiers et teste sur les 10 % suivants. C'est une simulation rigoureuse de ce qu'aurait donne le modele si on l'avait deploye en production a chaque date intermediaire.

La metrique d'evaluation est la **MAE**, c'est-a-dire la moyenne des erreurs absolues entre prediction et valeur reelle. Pourquoi MAE plutot que RMSE ?

Premierement parce qu'elle est **robuste aux outliers** : un point aberrant ne pese pas plus qu'un point normal.

Deuxiemement parce qu'elle est **directement interpretable** dans l'unite du parametre : si la MAE des nitrates vaut 3, cela veut dire que je me trompe en moyenne de 3 mg/L sur ma prediction.

La MAE finale d'un modele est la **moyenne des MAE des trois plis**.

---

## Slide 24 - Selection & resultats - 1:30

**[22:30 - 24:00]**

A partir de ces MAE, comment selectionner le meilleur modele ?

La regle est simple. Pour **chaque combinaison station × parametre**, je calcule la MAE backtest des cinq modeles et je retiens celui qui a la **MAE la plus faible**. Cela donne une selection automatique, objective, sans intervention humaine subjective.

J'ai cependant ajoute une **marge de tolerance** pour les modeles locaux : un modele local - Prophet ou SARIMA - n'est retenu que s'il bat les modeles globaux d'au moins quelques pourcents. Pourquoi ? Parce que les modeles locaux sont entraines sur tres peu de donnees - une seule station -, ils sont donc plus a risque de sur-apprendre. Cette marge garantit qu'on ne les selectionne que quand leur avantage est reellement significatif.

Le resultat global du projet, c'est **1 119 modeles entraines au total**, un par combinaison station × parametre. La distribution des meilleurs modeles est tres parlante : **RandomForest** sort gagnant dans 462 cas - 41 % -, **Prophet** dans 312 cas - 28 % -, **XGBoost** dans 182 cas - 16 % -, et **LightGBM** dans 163 cas - 15 %. SARIMA n'est jamais retenu comme meilleur, mais il sert de garde-fou.

Au-dela du choix du modele, j'ai associe a chaque prediction un **indicateur de confiance** calcule comme le rapport entre la MAE et la valeur moyenne du parametre. Le bilan : **35 % des series sont en confiance haute, 24 % en moyenne, 41 % en faible**. Ce 41 % est un point honnete a souligner : il correspond aux series ou j'ai peu de donnees historiques ou ou la variabilite est intrinsequement forte. C'est l'une des limites que je vais aborder en conclusion.

*[Transition : "Tout ce travail repose sur une architecture logicielle qu'il me reste a vous presenter."]*

---

# PARTIE 4 - ARCHITECTURE LOGICIELLE & DASHBOARD

## Slide 25 - Page de transition Partie 4 - 0:15

**[24:00 - 24:15]**

Derniere partie, plus courte : l'**architecture logicielle** et le **dashboard**. Comment tout cela tient ensemble et comment les resultats sont restitues.

---

## Slide 26 - Configuration centralisee & package - 1:30

**[24:15 - 25:45]**

Tout le projet est gouverne par **deux principes** d'ingenierie logicielle.

Le premier, c'est la **configuration centralisee** dans le fichier `config.yaml`. Ce fichier contient huit sections : `paths` pour tous les chemins du projet, `api` pour les URL des sources, `zone` pour la geographie, `temporal` pour les fenetres temporelles, `meteo` pour les variables Open-Meteo, `ml` pour les hyperparametres ML, `parametres` pour la liste des 32 parametres cibles, et `seuils` pour les classes de qualite. Aucun chemin, aucune URL, aucune valeur metier n'est codee en dur dans le code Python. Tout est lu via une seule fonction : `viseauoise.config.load_config()`.

Le second principe, c'est un **package Python installable**, structure en cinq modules :

- `viseauoise.config` qui charge la configuration ;
- `viseauoise.acquisition` qui regroupe stations, analyses et meteo ;
- `viseauoise.master` qui construit le referentiel ;
- `viseauoise.compression` qui nettoie ;
- et `viseauoise.ml` qui contient le pipeline ML complet.

L'installation se fait en une commande : `pip install -e .`, qui lit le fichier `pyproject.toml` conforme au standard PEP 621.

Cette installation expose **huit entry points en ligne de commande** : `viseauoise-stations`, `viseauoise-analyses`, `viseauoise-meteo`, `viseauoise-master`, `viseauoise-master-fix`, `viseauoise-master-sig`, `viseauoise-compress` et `viseauoise-predict`. Chacun execute une etape du pipeline de maniere independante.

J'ai egalement maintenu une **compatibilite ascendante** : les anciens scripts numerotes `scripts/0X_*.py` sont preserves comme fines entry points, ce qui garantit la reproductibilite des resultats anciens.

Une suite de **tests unitaires** avec pytest valide la configuration, le schema des predictions exportees, et le scoring de qualite.

---

## Slide 27 - Dashboard interactif - 1:00

**[25:45 - 26:45]**

Pour rendre tout cela accessible a un public non-technique, j'ai developpe un **dashboard HTML interactif**, organise en quatre pages.

**`index.html`** propose une vue d'ensemble du Beauvaisis avec quelques chiffres-cles.

**`public.html`** est l'**interface grand public** : une carte interactive avec toutes les stations, des couleurs selon la classe de qualite actuelle, et un clic ouvre la fiche detaillee d'une station.

**`analyse.html`** est la **vue scientifique** : pour chaque station et chaque parametre, on a l'historique mesure, la prediction du meilleur modele, l'intervalle de confiance basse-haute, et les predictions des autres modeles en surimpression pour comparaison.

**`methodologie.html`** documente la demarche - ce que je viens de vous presenter -, c'est une page pedagogique pour le grand public.

Sur le plan technique, j'ai delibere choisi du **HTML, CSS et JavaScript pur**, sans framework lourd. Les donnees sont chargees depuis un fichier JSON statique - `predictions.json`, environ **9,6 megaoctets** -, ce qui rend le dashboard **hebergeable sur n'importe quel serveur statique**, y compris GitHub Pages. Les graphiques sont en **Chart.js**, la carte en **Leaflet** avec des tuiles **OpenStreetMap**.

Les fonctionnalites cles : affichage de la prediction centrale et des bornes basse / haute, code couleur DCE, filtres par station, parametre et horizon - court 6 mois ou long 12 mois -, et export CSV des series et des predictions.

---

## Slide 28 - Limites, perspectives & conclusion - 2:30

**[26:45 - 29:15]**

Pour conclure, je veux partager un **bilan honnete** des limites et des perspectives.

Cote **limites**, quatre points meritent d'etre soulignes.

Premierement, **41 % des series ont une confiance faible**, ce qui est un chiffre eleve. Il s'explique principalement par l'historique trop court de certaines stations ou par la variabilite intrinseque de certains parametres - les pesticides notamment, qui sont souvent en dessous du seuil de detection.

Deuxiemement, je n'integre **pas encore les debits hydrologiques**. Or le debit conditionne directement la dilution des polluants. C'est une limite claire.

Troisiemement, je ne prends **pas en compte les evenements ponctuels** comme les rejets accidentels ou les crues exceptionnelles. Mes modeles predisent une dynamique moyenne, pas des chocs.

Quatriemement, je n'ai pas implemente de **modele d'ensemble** type stacking, qui combinerait les predictions de plusieurs modeles. C'est probablement la voie d'amelioration la plus prometteuse a court terme.

Cote **perspectives**, plusieurs pistes sont deja identifiees.

Integrer les **chroniques de debit** disponibles via Hub'Eau hydrometrie. Tester un **modele d'ensemble** pondere par la MAE de chaque modele. **Etendre le projet** a d'autres bassins - Aisne, Somme - pour valider la generalisation. Coupler le modele statistique avec un **modele physique** type SWAT ou MODFLOW pour mieux contraindre les predictions a long terme. Et enfin, mettre en place un **refresh mensuel automatise** pour passer d'un projet de recherche a un outil operationnel.

**En resume**, ce que je crois avoir demontre avec VisEauOise, c'est qu'il est possible d'**industrialiser un pipeline de prediction de la qualite de l'eau** avec des donnees publiques, du Python open-source, et cinq modeles ML compares objectivement. Les resultats - 1 119 modeles entraines, dont 35 % en confiance haute - ouvrent une voie operationnelle pour les agences de l'eau.

Et tout est **reproductible** : il suffit de cloner le depot, de lancer `pip install -e .`, puis `viseauoise-predict`, et le pipeline complet se rejoue. Le code, la documentation et le dashboard sont disponibles en open-source.

---

## Conclusion orale - 0:45

**[29:15 - 30:00]**

*[Lever les yeux du support, parler a la salle.]*

Pour ma derniere minute, je voudrais elargir un peu.

Ce projet est ne d'un constat simple : on dispose en France de **donnees publiques d'une qualite exceptionnelle** sur la qualite de l'eau, mais on en exploite encore tres peu pour de la prediction. La DCE impose un monitoring dense, mais elle ne dit rien de l'**anticipation**. Or anticiper, c'est pouvoir agir.

VisEauOise est une preuve de concept dans ce sens. Les outils sont la, les donnees sont la, et les modeles fonctionnent. Le passage a l'echelle, lui, releve d'un choix politique et institutionnel.

A titre personnel, ce projet m'a permis de toucher a presque tous les pans de la science des donnees : APIs publiques, ETL, geomatique, Machine Learning, validation statistique, ingenierie logicielle, et restitution graphique. C'est exactement ce que j'attendais d'un MIR.

Je vous remercie pour votre attention, et je suis maintenant disponible pour repondre a vos questions.

*[Sourire, tete legerement inclinee, attendre les questions sans precipitation.]*

---

# Annexes - Conseils pour la presentation orale

## Avant l'expose

- **Repeter au moins 3 fois** a voix haute, debout, idealement face a un public test (un proche).
- **Chronometrer** : viser 28 minutes a la repetition, pour avoir 2 minutes de marge le jour J.
- **Preparer un verre d'eau** sur la table, et ne pas hesiter a en boire pendant les transitions.

## Pendant l'expose

- **Regarder la salle**, pas les slides ni les notes. Le support est derriere vous, pas devant.
- **Marquer les transitions** entre parties : pause de 2-3 secondes, deplacement de quelques pas.
- **Ne pas lire** mot a mot ce script : il est la pour structurer, pas pour etre recite.
- **Articuler les chiffres** : "cent quarante-trois stations", pas "143" lu trop vite.
- **Ralentir sur les concepts cles** : DCE, MAE, walk-forward, gradient boosting.

## Vocabulaire a maitriser parfaitement

- **DCE** : Directive Cadre sur l'Eau (2000/60/CE).
- **MAE** : Mean Absolute Error - erreur absolue moyenne.
- **Walk-forward** : validation glissante respectant l'ordre temporel.
- **Gradient boosting** : entrainement sequentiel d'arbres correcteurs.
- **Bagging** : moyenne d'arbres independants entraines sur des bootstraps.
- **No Free Lunch** : aucun algorithme n'est universellement meilleur.
- **Aquifere de la craie** : nappe principale du Beauvaisis, dans la craie senonienne.
- **NDVI** : Normalized Difference Vegetation Index - indice satellite de vegetation.
- **SARIMA** : Seasonal AutoRegressive Integrated Moving Average.
- **Prophet** : modele additif decomposable de Meta.

## En cas de probleme technique

- Si le PowerPoint plante : reprendre a l'oral en suivant ce script, qui est auto-suffisant.
- Si on vous coupe sur le timing : sauter directement aux **slides 17, 23, 24 et 28** (les plus importantes).
- Si une question vous deborde : "C'est une excellente question. Pour y repondre completement, j'aurais besoin de revenir sur [tel point]. Voici ce que je peux dire de maniere certaine : [...]".
