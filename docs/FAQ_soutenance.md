# FAQ Soutenance VisEauOise - Questions anticipees & reponses detaillees

> **Objectif** : preparer la phase de questions du jury. ~50 questions reparties en 9 themes.
> **Mode d'emploi** : chaque reponse est calibree pour 30 a 60 secondes a l'oral. Les passages **en gras** sont les mots-cles a placer absolument. Les *passages en italique* sont des elements de seconde defense si le jury creuse.
> **Strategie generale** : repondre directement (pas de "c'est une excellente question"), donner un chiffre ou un fait concret, puis nuancer.

---

## SOMMAIRE

1. [Questions sur le contexte scientifique](#1-contexte-scientifique)
2. [Questions sur les donnees et sources](#2-donnees-et-sources)
3. [Questions sur le pre-traitement et le feature engineering](#3-pre-traitement-et-feature-engineering)
4. [Questions sur le choix des modeles ML](#4-choix-des-modeles-ml)
5. [Questions techniques sur chaque modele](#5-techniques-par-modele)
6. [Questions sur la validation et l'evaluation](#6-validation-et-evaluation)
7. [Questions sur les resultats et leur interpretation](#7-resultats-et-interpretation)
8. [Questions sur l'architecture logicielle](#8-architecture-logicielle)
9. [Questions critiques et pieges](#9-questions-critiques-et-pieges)

---

## 1. CONTEXTE SCIENTIFIQUE

### Q1.1 - Pourquoi avoir choisi le sujet de la qualite de l'eau ?

Trois raisons. **Premierement**, c'est un enjeu de sante publique majeur - **2,2 milliards de personnes** sans acces a une eau potable securisee selon l'OMS. **Deuxiemement**, c'est un domaine ou les donnees publiques francaises sont d'une qualite exceptionnelle, ce qui est rare et a exploiter. **Troisiemement**, c'est un sujet ou la prediction est sous-developpee : la DCE impose le **monitoring** mais ne dit rien de l'**anticipation**. Combler cet ecart, c'est apporter une vraie valeur scientifique.

### Q1.2 - Quelle est la difference entre qualite chimique et qualite ecologique au sens de la DCE ?

La **qualite chimique** est evaluee sur 45 substances prioritaires, jugee Bonne ou Pas Bonne, sans gradation. La **qualite ecologique** est evaluee sur des indicateurs biologiques - poissons, invertebres, diatomees - et physico-chimiques generaux, classee en 5 etats : Tres bon, Bon, Moyen, Mediocre, Mauvais. **Mon projet se concentre sur le volet physico-chimique**, qui sert de support a la qualite ecologique. *Je n'aborde pas les indicateurs biologiques, qui necessitent un autre type de donnees - inventaires de terrain.*

### Q1.3 - Pourquoi le Beauvaisis et pas la France entiere ?

Pour **trois raisons pragmatiques**. D'abord, la **densite de stations** : **143 stations** dans un rayon de 40 km, c'est suffisant pour faire du Machine Learning robuste sans extrapoler. Ensuite, l'**ancrage local** : le projet est realise a UniLaSalle Beauvais, donc sur un terrain dont je connais la geologie et les pressions. Enfin, c'est un territoire **representatif** des problematiques regionales : agriculture intensive, aquifere vulnerable, urbanisation. *L'extension a la France entiere est une perspective, mais demande des ressources de calcul superieures.*

### Q1.4 - Qu'est-ce qu'un aquifere de la craie et pourquoi est-il important ici ?

L'**aquifere de la craie** est une nappe d'eau souterraine logee dans la **craie senonienne**, qui constitue le sous-sol dominant du Beauvaisis et plus largement du Bassin parisien. Il alimente l'essentiel de l'**eau potable** locale. Sa specificite, c'est sa **vulnerabilite** : la craie est fissuree, les infiltrations sont rapides, ce qui signifie qu'un polluant epandu en surface peut atteindre la nappe en quelques mois - parfois quelques semaines. C'est pour cette raison que j'integre les **niveaux pieziometriques ADES** comme variable predictive.

### Q1.5 - Quel est l'apport scientifique original de votre travail ?

Il y a **trois apports**.

D'abord, l'**integration de quatre sources publiques** dans un seul referentiel reproductible - travail rarement fait a cette echelle.

Ensuite, la **comparaison systematique de cinq modeles** mixant approches globales et locales, sur 1 119 series temporelles, ce qui donne une **base empirique robuste** pour orienter de futurs travaux.

Enfin, la **mise a disposition d'un dashboard public** et d'un code open-source : c'est une **contribution operationnelle**, pas seulement academique.

---

## 2. DONNEES ET SOURCES

### Q2.1 - Pourquoi Hub'Eau plutot qu'une autre source de donnees qualite ?

Hub'Eau est l'**API officielle d'Eaufrance** maintenue par l'OFB. Elle agrege les donnees produites par les **agences de l'eau** - c'est donc la source la plus exhaustive et la plus a jour disponible en France. Les alternatives seraient soit des **bases regionales** moins homogenes, soit des **donnees academiques** souvent incompletes. Hub'Eau a aussi l'avantage d'etre **gratuite, sans authentification**, et **bien documentee**, avec un format standardise.

### Q2.2 - Quelle est la fiabilite des donnees Hub'Eau ?

Elle est **tres bonne** sur le plan analytique - les laboratoires sont accredites COFRAC -, mais elle est **inegale dans le temps et l'espace**. Certaines stations ont des historiques de 20 ans, d'autres seulement 2 ans. La frequence est variable : journaliere pour certaines stations en alerte, trimestrielle pour la majorite. C'est cette heterogeneite qui justifie ma strategie multi-modeles : **un modele unique ne peut pas s'adapter a toutes les configurations**.

### Q2.3 - Comment gerez-vous les valeurs sous le seuil de detection ?

C'est un point delicat. Hub'Eau les marque par un code specifique. **Je les remplace par la moitie du seuil de detection** - c'est la convention la plus repandue en chimie analytique. *L'alternative serait une approche plus sophistiquee type Tobit regression ou imputation par maximum de vraisemblance, mais le gain serait marginal vu que les pesticides representent une minorite des observations.*

### Q2.4 - Pourquoi 32 parametres et pas plus ou moins ?

J'ai retenu les **32 parametres les plus surveilles** dans Hub'Eau, qui couvrent les quatre familles de pollution : **physico-chimie generale, nutriments, metaux lourds, pesticides**. Aller au-dela aurait inclus des parametres avec **trop peu de mesures** - certains pesticides exotiques n'ont que quelques dizaines de points sur 20 ans -, donc impossibles a modeliser. En descendre aurait neglige des polluants prioritaires au sens de la DCE.

### Q2.5 - Pourquoi Open-Meteo plutot que Meteo France ?

Trois raisons. Open-Meteo est **gratuite et sans cle d'authentification**, alors que l'API Meteo France necessite des credentials et a des quotas plus stricts. Open-Meteo **integre les modeles ECMWF et Meteo France** - donc on retrouve la meme physique sous-jacente -, a une **resolution de 11 km**, et offre 80 ans d'historique en plus de previsions a 16 jours. *Pour un projet open-source reproductible, Open-Meteo etait le meilleur compromis.*

### Q2.6 - Que represente concretement le `current_level` issu d'ADES ?

C'est le **niveau pieziometrique** - autrement dit la hauteur de la nappe phreatique - mesure a la station ADES la plus proche, exprime en metres NGF. C'est un **indicateur indirect de la recharge** de la nappe : un niveau qui monte traduit une bonne infiltration recente, ce qui peut signaler un transfert imminent de polluants vers les rivieres. C'est une variable predictive utile, particulierement pour les nitrates.

### Q2.7 - Comment integrez-vous les donnees SIG dans le ML ?

Par **jointure spatiale** dans le script `04c_master_sig.py`. Pour chaque station Hub'Eau geolocalisee, je calcule autour d'elle - typiquement dans un buffer d'**1 km** - le pourcentage de surface agricole d'apres Copernicus CLC, le NDVI moyen issu de Sentinel-2, et la distance a la STEP la plus proche d'apres BD Carthage. Ces variables enrichissent le `master_table` et deviennent des features ML.

### Q2.8 - Quelle est la couverture temporelle exacte de votre jeu de donnees ?

**De 2006 a 2026**, soit **20 annees pleines**. Le choix de 2006 comme borne basse correspond au **debut effectif de la collecte massive** par les agences de l'eau apres la mise en oeuvre operationnelle de la DCE. *Avant 2006, les donnees existent mais sont tres parcellaires et incompletes selon les stations.*

### Q2.9 - Combien de mesures finales obtenez-vous au total ?

**30 254 mesures** apres compression, reparties sur **143 stations** et **32 parametres**, ce qui donne **1 119 combinaisons station x parametre** modelisables. Avant compression, on avait **17 Go** de donnees brutes contenant beaucoup de doublons et de redondances analytiques.

---

## 3. PRE-TRAITEMENT ET FEATURE ENGINEERING

### Q3.1 - Comment avez-vous gere les valeurs manquantes ?

De **trois manieres differentes** selon le contexte.

Pour les **modeles globaux** - LightGBM, XGBoost, RandomForest -, j'**exploite la gestion native** des NaN par ces algorithmes : ils apprennent eux-memes ou diriger les valeurs manquantes dans les arbres.

Pour les **modeles locaux** - Prophet -, qui gere les NaN nativement aussi, je les conserve.

Pour **SARIMA**, qui ne tolere pas les NaN, je fais une **interpolation lineaire** sur les trous courts et j'exclus la serie si les trous sont trop importants.

### Q3.2 - Pourquoi avoir choisi un encodage cyclique pour le mois ?

Parce qu'un **encodage numerique brut** dirait au modele que decembre (12) est tres loin de janvier (1), alors que ce sont des mois adjacents dans le cycle annuel. Le **codage en sinus et cosinus** preserve la **proximite cyclique** : decembre et janvier ont des representations geometriquement proches dans l'espace (sin, cos). C'est une astuce classique pour les series saisonnieres.

### Q3.3 - Comment justifiez-vous le choix des lags 1, 3, 6, 12 ?

Ces lags **couvrent les principales echelles temporelles** d'inertie : le **lag 1** capture la persistance immediate - le mois precedent est le meilleur predicteur du mois courant -, le **lag 3** capture la dynamique trimestrielle, le **lag 6** la dynamique semestrielle, et le **lag 12** la **memoire annuelle** - "il y a un an, etait-on en periode similaire ?". *Tester d'autres lags - 2, 4, 9 - n'apportait pas d'amelioration significative dans mes essais preliminaires.*

### Q3.4 - Le `lag_1` capture deja la majeure partie de la variance, n'est-ce pas un risque ?

C'est exact, l'analyse d'importance de variables montre que `lag_1` peut peser jusqu'a 95 % dans certains modeles. Ce n'est **pas un probleme en soi** - c'est meme une caracteristique attendue des series temporelles -, mais **j'en suis conscient**. Pour eviter qu'il ecrase les autres signaux, j'ai ajoute des features **non-redondantes** : meteo, contexte SIG, niveau pieziometrique. *Une approche complementaire serait de modeliser explicitement la difference y(t) - y(t-1) au lieu de y(t), mais cela compliquerait l'interpretation.*

### Q3.5 - Avez-vous teste une normalisation/standardisation des features ?

Non, **car ce n'est pas necessaire** pour les modeles a base d'arbres - LightGBM, XGBoost, RandomForest -, qui sont **invariants aux transformations monotones** des features. La normalisation aurait ete utile pour des modeles lineaires ou des reseaux de neurones. *C'est une economie de pre-traitement legitime dans mon contexte.*

### Q3.6 - Comment construisez-vous les anomalies meteo ?

Pour chaque variable meteo - temperature, precipitations, humidite -, je calcule la **normale climatique trentenaire** sur la periode 1991-2020. Pour chaque mois donne, l'**anomalie** est la difference entre la valeur observee et la moyenne historique pour ce meme mois calendaire. Cela isole les **annees atypiques** - canicule, secheresse - des cycles saisonniers normaux.

### Q3.7 - Qu'est-ce que la "compression" exactement ?

C'est le processus de **dedoublonnage et d'agregation** implemente dans le script 05. Hub'Eau renvoie plusieurs mesures pour une meme date et station - laboratoires differents, fractions analytiques differentes, unites differentes. Ma compression :
1. Definit une **cle unique** : (station, parametre, date, fraction).
2. **Moyenne ponderee** par la qualite analytique declaree.
3. **Conversion** vers une unite cible.
4. **Agregation mensuelle** finale.

Resultat : **17 Go -> 287 Mo**, soit **-98 %**, sans perte d'information utile.

---

## 4. CHOIX DES MODELES ML

### Q4.1 - Pourquoi cinq modeles et pas un seul ? (question recurrente)

Pour **deux raisons**.

Theorique : le **theoreme du No Free Lunch** (Wolpert, 1996) demontre qu'**aucun algorithme n'est universellement meilleur**. La performance depend du jeu de donnees.

Empirique : mes series sont **tres heterogenes** - de 8 a 240 points. Un seul modele ne peut pas etre optimal partout. Le mix global/local permet de capturer les deux regimes : modeles globaux quand peu de donnees par station, modeles locaux quand beaucoup. La distribution finale - 41 % RandomForest, 28 % Prophet, 16 % XGBoost, 15 % LightGBM - **valide ce choix a posteriori**.

### Q4.2 - Pourquoi pas un Deep Learning (LSTM, Transformer) ?

**Trois raisons** pragmatiques.

D'abord, le **volume de donnees est insuffisant** : 30 000 mesures reparties sur 1 119 series, c'est largement en-dessous du seuil ou les reseaux de neurones surpassent les arbres - typiquement >100 000 echantillons par modele.

Ensuite, les **modeles a base d'arbres restent l'etat de l'art sur donnees tabulaires**, comme l'a montre Grinsztajn et al. en 2022.

Enfin, l'**interpretabilite** : un LightGBM expose facilement l'importance des features, un LSTM beaucoup moins. *Ce serait une perspective interessante avec un jeu de donnees plus grand.*

### Q4.3 - Pourquoi pas du clustering en amont des stations ?

C'est une **piste interessante** que j'ai consideree. L'idee serait de regrouper les stations similaires et d'entrainer un modele par cluster. Je ne l'ai pas fait pour deux raisons : **les modeles globaux font deja ce travail implicitement** via les variables stationnelles encodees, et **la complexite supplementaire** ne se justifiait pas a ce stade. *C'est une perspective listee dans la conclusion.*

### Q4.4 - Pourquoi avoir mixe modeles globaux et locaux ?

Parce qu'ils ont **des forces complementaires**. Les **modeles globaux** mutualisent l'information entre stations - ils sont robustes meme quand une station a peu de donnees, et capturent les regularites generales. Les **modeles locaux** specialisent leur apprentissage sur une serie unique - ils capturent finement la saisonnalite et la tendance specifiques. La selection automatique par MAE laisse les **donnees decider** lequel est meilleur.

### Q4.5 - Pourquoi avoir choisi LightGBM et XGBoost separement, ils ne font pas la meme chose ?

Si, ils font tous les deux du gradient boosting, mais avec des **strategies differentes**. LightGBM pousse les arbres **leaf-wise** - profondeur asymetrique, plus expressif - alors que XGBoost pousse **level-wise** - arbres equilibres, plus regulier. Leur **sensibilite aux outliers** et a la **regularisation** differe. Sur les 1 119 modeles, on retrouve 163 cas ou LightGBM gagne et 182 ou XGBoost gagne - donc **dans environ 30 % des cas, le choix entre les deux fait une difference reelle**. C'est un argument empirique fort pour les garder tous les deux.

### Q4.6 - N'auriez-vous pas pu faire un ensemble (stacking) plutot que de selectionner un seul modele ?

Si, c'est une **bonne piste** que je liste explicitement dans les perspectives. Le stacking aurait probablement ameliore la MAE moyenne de quelques pourcents. Je ne l'ai pas implemente parce que **mon objectif premier etait la comparaison interpretable** des modeles - on perd cette interpretabilite dans un ensemble. *De plus, le stacking aurait demande une couche supplementaire de validation pour eviter le data leakage, ce qui aurait alourdi le pipeline.*

### Q4.7 - Pourquoi pas un modele bayesien hierarchique ?

C'est une approche **statistiquement plus elegante** - on aurait modelise explicitement la hierarchie station > parametre. Mais elle est **beaucoup plus couteuse en calcul** - inference MCMC sur 1 119 series - et **moins accessible** a des utilisateurs non statisticiens. Prophet capture deja une partie de cette hierarchie via son cadre bayesien sous-jacent, ce qui m'a paru un bon compromis. *Une these complete sur ce sujet serait possible.*

---

## 5. TECHNIQUES PAR MODELE

### Q5.1 - Expliquez le principe du gradient boosting en une phrase

C'est l'**entrainement sequentiel d'arbres faibles**, ou chaque nouvel arbre apprend a corriger les erreurs residuelles des arbres precedents, en suivant le **gradient de la fonction de perte**.

### Q5.2 - Quelle est la difference entre boosting et bagging ?

Le **bagging** - utilise par RandomForest - entraine N arbres **independamment** sur des echantillons bootstrap, puis moyenne leurs predictions. Cela reduit la **variance**. Le **boosting** - utilise par LightGBM et XGBoost - entraine N arbres **sequentiellement**, chacun corrigeant les erreurs du precedent. Cela reduit le **biais**. Bagging = parallelisable et robuste. Boosting = plus precis mais plus sensible au sur-apprentissage.

### Q5.3 - Pourquoi RandomForest est-il le grand gagnant dans vos resultats (41 %) ?

Parce qu'il est le **plus robuste sur les series courtes ou bruitees**, qui representent une part significative de mon jeu. Le **boosting** tend a sur-apprendre quand les donnees sont rares, alors que le **bagging** moyenne plusieurs arbres independants - c'est moins precis sur les series longues, mais plus stable sur les series difficiles. *Ce resultat est coherent avec la litterature : RandomForest reste imbattable comme baseline robuste sur petits jeux de donnees.*

### Q5.4 - Comment Prophet decompose-t-il une serie temporelle ?

En **trois composantes additives** : `y(t) = g(t) + s(t) + h(t) + epsilon`. **g(t)** est la tendance - lineaire ou logistique. **s(t)** est la saisonnalite, modelisee par des **series de Fourier** (annuelle, mensuelle, hebdomadaire). **h(t)** est l'effet d'evenements ponctuels - jours feries, evenements specifiques. *Je n'utilise pas h(t) faute d'evenements identifies dans mon contexte.*

### Q5.5 - Comment Prophet calcule-t-il les intervalles de confiance ?

Par **simulation Monte Carlo** dans le cadre bayesien sous-jacent. Stan - le moteur d'inference - genere plusieurs centaines de trajectoires possibles, et l'intervalle est defini par les **quantiles 10 % et 90 %** de cette distribution. C'est pour cela que mes intervalles Prophet sont **legerement stochastiques** : deux executions ne donnent pas exactement les memes bornes, mais les centrales restent identiques.

### Q5.6 - Quels sont les parametres p, d, q de SARIMA ?

**p** est l'ordre **autoregressif** - nombre de valeurs passees utilisees. **d** est l'ordre d'**integration** - nombre de differenciations pour rendre la serie stationnaire. **q** est l'ordre de la **moyenne mobile** - nombre d'erreurs passees utilisees. Les majuscules **P, D, Q, s** correspondent aux memes parametres pour la composante **saisonniere**, avec **s = 12** pour des series mensuelles. J'utilise (1,1,1)(1,1,1,12) qui est un jeu standard.

### Q5.7 - Pourquoi SARIMA n'est-il jamais selectionne dans vos resultats ?

Parce que les **modeles modernes** - boosting et Prophet - le battent quasi-systematiquement quand la serie a suffisamment de donnees. SARIMA reste competitif uniquement sur des series **tres courtes et tres regulieres**, ce qui est rare dans mon contexte. **Mais il sert de garde-fou** : tant qu'il existe au moins un modele qui le bat, je sais que les ML modernes apportent une plus-value reelle.

### Q5.8 - Quelle est la complexite algorithmique de RandomForest ?

**O(N x M x log(N) x sqrt(F))** ou N = nombre d'echantillons, M = nombre d'arbres, F = nombre de features. Le sqrt(F) vient du sous-echantillonnage des features a chaque split. Pour mes ordres de grandeur - N=30000, M=300, F=50 -, l'entrainement prend **quelques secondes par modele**.

### Q5.9 - Comment LightGBM gere-t-il les variables categoriques ?

Il les gere **nativement** sans one-hot encoding, en utilisant un algorithme specifique decrit dans Fisher (1958) qui trouve la **partition optimale** des modalites en O(k log k) - ou k est le nombre de modalites. *C'est l'un des avantages principaux par rapport a XGBoost classique.*

### Q5.10 - Pourquoi un learning rate de 0,05 et pas 0,1 ou 0,01 ?

C'est un **compromis classique**. Un learning rate plus eleve (0,1) entrainerait plus vite mais avec plus de risque de sur-apprentissage. Un learning rate plus faible (0,01) demanderait plus d'arbres pour converger - et donc plus de temps. **0,05 est la valeur par defaut recommandee** par les auteurs de LightGBM pour des donnees tabulaires de taille moyenne, et mes essais ne montrent pas d'amelioration significative en dehors de cette plage.

---

## 6. VALIDATION ET EVALUATION

### Q6.1 - Pourquoi un walk-forward et pas une cross-validation classique ?

Parce qu'une **cross-validation classique** par random split utiliserait des points du **futur** pour predire le **passe**, ce qui est **methodologiquement faux** pour des series temporelles. Le walk-forward respecte rigoureusement l'ordre temporel : on entraine sur le passe, on teste sur le futur immediat. C'est la seule maniere de simuler honnetement les conditions reelles de prediction.

### Q6.2 - Pourquoi 3 plis et pas 5 ou 10 ?

Trois plis est un **compromis entre robustesse statistique et cout de calcul**. Avec 5 ou 10 plis, on aurait des estimations de MAE plus stables mais on multiplierait le temps d'entrainement. Comme j'entraine deja **5 modeles x 1 119 series x 3 plis = 16 785 entrainements**, passer a 10 plis aurait porte ce nombre a 55 950 - ingerable sans cluster. *Trois plis donne une estimation suffisamment stable pour selectionner le meilleur modele.*

### Q6.3 - Pourquoi MAE et pas RMSE ?

Pour deux raisons.

Premierement, la **MAE est robuste aux outliers** : un point aberrant ne pese pas plus qu'un point normal. RMSE eleverait au carre les erreurs et donnerait un poids disproportionne aux outliers - ce qui poserait probleme avec les donnees Hub'Eau qui contiennent parfois des erreurs de saisie.

Deuxiemement, la **MAE est interpretable** dans l'unite du parametre : MAE de 3 sur les nitrates = "je me trompe en moyenne de 3 mg/L". RMSE n'a pas cette propriete.

### Q6.4 - Avez-vous calcule un R^2 ou un MAPE ?

Je calcule la **MAE comme metrique principale**, mais le code expose aussi le **MAPE** - Mean Absolute Percentage Error - qui est utile pour comparer des series d'echelles tres differentes. Le R^2 est moins pertinent pour des series temporelles - il peut etre eleve meme quand le modele se contente de reproduire la tendance, sans capter la dynamique. *Je peux le calculer si necessaire, mais ce n'est pas la metrique de selection.*

### Q6.5 - Comment definissez-vous l'indicateur de confiance ?

C'est le **rapport entre la MAE et la valeur moyenne du parametre** sur la serie. Si MAE/moy < 10 %, confiance **haute**. Entre 10 % et 25 %, confiance **moyenne**. Au-dela de 25 %, confiance **faible**. C'est un **indicateur normalise** qui permet de comparer la fiabilite entre parametres d'unites differentes.

### Q6.6 - 41 % de confiance faible, c'est beaucoup. Comment l'expliquez-vous ?

C'est un chiffre que **j'assume** et que j'expose explicitement. Il s'explique par **trois facteurs**.

D'abord, certaines series ont un **historique tres court** - moins de 24 points - et ne permettent pas un apprentissage solide.

Ensuite, certains parametres - notamment les pesticides - sont souvent **sous le seuil de detection** : leur valeur est artificielle et leur dynamique difficile a modeliser.

Enfin, certaines series ont une **variabilite intrinseque elevee** liee a des evenements ponctuels (rejets, crues) que mes modeles ne capturent pas. **C'est aussi une force du projet** : reconnaitre ces limites plutot que les masquer.

### Q6.7 - Comment etes-vous sur de l'absence de data leakage ?

Plusieurs garde-fous.

**Premierement**, le walk-forward respecte l'ordre temporel - aucune information du futur n'entre dans l'entrainement.

**Deuxiemement**, les variables de lag sont calculees sur la serie d'entrainement uniquement, jamais sur l'ensemble.

**Troisiemement**, les normalisations meteo - normale 30 ans - sont calculees sur la periode complete et n'introduisent pas de leakage. *J'ai egalement teste un baseline naif (lag_1 = prediction) pour verifier que les modeles apportent une plus-value reelle.*

### Q6.8 - Comment avez-vous selectionne les hyperparametres ?

J'ai utilise des **hyperparametres recommandes** par la documentation officielle de chaque librairie, eventuellement ajustes apres quelques essais manuels sur un sous-ensemble representatif. **Je n'ai pas fait de grid search ou d'optimisation bayesienne** systematique, parce que cela aurait demande un temps de calcul disproportionne pour un gain marginal. *Une optimisation Optuna serait une perspective d'amelioration.*

---

## 7. RESULTATS ET INTERPRETATION

### Q7.1 - Quelle est la qualite globale de vos predictions ?

Sur les **1 119 modeles** entraines, **35 % sont en confiance haute** (MAE < 10 % de la moyenne), **24 % en confiance moyenne**, et **41 % en confiance faible**. Pour la moitie des series, les predictions a 6 mois sont donc utilisables avec un niveau de fiabilite acceptable. Pour l'autre moitie, elles sont a prendre comme un ordre de grandeur, pas comme une prediction operationnelle.

### Q7.2 - Quelles sont les variables les plus influentes ?

D'apres l'analyse d'importance des features sur les modeles boosting :

1. **lag_1** (~95 %) : la valeur du mois precedent.
2. **current_level** (niveau pieziometrique, ~82 %) : indicateur de recharge.
3. **roll_12** (moyenne sur 12 mois, ~70 %) : tendance saisonniere.
4. **mois encode** (~50 %) : effet calendaire.
5. **precipitations cumulees 3 mois** (~40 %) : forcage meteo.

Les variables SIG (NDVI, % agricole) ont une importance moindre mais **non negligeable** sur certains parametres specifiques.

### Q7.3 - Sur quel parametre vos modeles sont-ils les meilleurs ?

Sur les **nitrates et la conductivite**, qui sont des parametres a **forte saisonnalite** et **historique long**. Sur ces parametres, la confiance haute depasse 60 %. A l'inverse, les **pesticides** sont les plus difficiles : faible historique, beaucoup de valeurs sous seuil, dynamique erratique - confiance haute autour de 15 %.

### Q7.4 - Vos modeles peuvent-ils predire un evenement extreme (pollution accidentelle) ?

**Non.** C'est une **limite assumee** : mes modeles predisent une **dynamique moyenne**, pas des chocs ponctuels imprevisibles. Une pollution accidentelle - rejet industriel, fuite - serait detectee a posteriori dans les mesures, mais pas anticipee. C'est l'**ecart structurel** entre prediction statistique et prediction physique.

### Q7.5 - Comment interpretez-vous le fait que RandomForest soit le plus souvent meilleur ?

Cela montre que **mes series sont, en moyenne, plus difficiles que faciles** : RandomForest excelle precisement dans les conditions ou le boosting sur-apprend. C'est un **signal sur la nature des donnees**, pas un defaut des autres modeles. *Sur un jeu plus regulier et plus long - une serie meteo continue par exemple - le classement serait probablement inverse.*

### Q7.6 - Vos predictions sont-elles utilisables en operationnel par une agence de l'eau ?

**Pas en l'etat**, mais elles constituent une **base solide** pour un futur outil operationnel. Pour passer en operationnel, il faudrait : un **refresh mensuel automatise**, l'**integration des debits** hydrologiques, un **systeme d'alertes** sur depassement de seuil, et une **validation institutionnelle** - probablement par les agences de l'eau elles-memes.

### Q7.7 - Quelle est la difference entre vos predictions a 6 mois et 12 mois ?

Les predictions a **6 mois (court terme)** sont **plus fiables** : la MAE est typiquement 30 % plus basse qu'a 12 mois. C'est attendu : plus l'horizon est lointain, plus l'incertitude s'accumule. **L'horizon long (12 mois) est conserve comme indicateur de tendance**, pas comme prediction precise.

---

## 8. ARCHITECTURE LOGICIELLE

### Q8.1 - Pourquoi avoir choisi Python ?

Pour **trois raisons**. C'est le **langage standard de la data science** - ecosysteme ML mature (scikit-learn, LightGBM, XGBoost, Prophet, statsmodels). Il est **gratuit et multi-plateforme**, ce qui garantit la reproductibilite. Et il dispose de **bibliotheques excellentes** pour les APIs web (requests), le geospatial (geopandas), et la visualisation (matplotlib, plotly).

### Q8.2 - Pourquoi un fichier YAML pour la configuration ?

Parce que YAML est **lisible par un non-developpeur**, supporte les **commentaires**, gere les **listes et dictionnaires imbriques**, et est **standard** dans l'ecosysteme DevOps. JSON aurait fait l'affaire mais sans commentaires, ce qui est genant pour de la documentation. *INI aurait ete trop limite, et XML trop verbeux.*

### Q8.3 - Pourquoi un package Python plutot qu'un dossier de scripts ?

Pour la **maintenabilite et la reutilisabilite**.

Un package permet : `import` propres entre modules, **installation pip** avec resolution des dependances, **entry points CLI** generes automatiquement, **tests unitaires** organises, et **versionnement semantique**. Le projet est passe d'un dossier de scripts a un package installable sans casser la compatibilite avec les anciens scripts numerotes - principe d'**evolution sans rupture**.

### Q8.4 - Comment garantissez-vous la reproductibilite des resultats ?

Par **quatre mecanismes**.

**Random seeds fixes** (42) dans tous les modeles ML.
**Versions des dependances** epinglees dans `pyproject.toml`.
**Donnees brutes archivees** dans `data/raw/`.
**Pipeline idempotent** : on peut le rejouer integralement avec une seule commande.

Les seuls elements stochastiques restants sont les **intervalles de confiance Prophet** qui dependent du sampler MCMC - mais les valeurs centrales sont deterministes.

### Q8.5 - Pourquoi un dashboard HTML pur et pas une application React ou Streamlit ?

**Trois raisons.** Un dashboard HTML pur est **hebergeable sur n'importe quel serveur statique**, y compris GitHub Pages - aucun serveur Python a maintenir. Il est **rapide a charger** et n'a pas de barriere d'entree pour l'utilisateur final. Il est **leger** : pas de dependance lourde a installer. *Streamlit aurait ete plus rapide a developper mais imposait un serveur Python permanent, ce qui n'etait pas mon objectif.*

### Q8.6 - Combien de temps prend une execution complete du pipeline ?

Environ **2 a 3 heures** sur un PC standard.

Acquisition Hub'Eau : ~30 min.
Acquisition meteo : ~10 min.
Construction master_table + SIG : ~5 min.
Compression : ~2 min.
ML pipeline : **2 heures** - c'est le poste dominant, principalement Prophet et SARIMA qui sont lents. *Les modeles globaux (LightGBM, XGBoost, RF) prennent moins de 10 minutes au total.*

### Q8.7 - Vos tests unitaires couvrent-ils l'ensemble du code ?

Non, ils couvrent **les fonctions critiques** : chargement de la configuration, validation du schema des predictions exportees, fonction de scoring des classes de qualite. Le code d'acquisition - qui depend d'APIs externes - est plus difficile a tester unitairement et serait teste par des **tests d'integration** sur jeu de donnees factice. *La couverture pourrait etre etendue en perspective.*

### Q8.8 - Comment gerez-vous les changements de version des APIs externes ?

Par deux mecanismes.

**Logging systematique** des codes HTTP et des structures de reponse.

**Tests de schema** sur les donnees recuperees, qui declenchent une alerte si la structure change.

*A long terme, il faudrait un systeme de monitoring continu, mais c'est au-dela du scope d'un projet de recherche.*

---

## 9. QUESTIONS CRITIQUES ET PIEGES

### Q9.1 - Vos predictions n'ont-elles pas un risque de causer des decisions politiques sur de fausses bases ?

C'est un **risque legitime**, et c'est pourquoi **j'expose systematiquement la confiance** de chaque prediction. Une prediction en confiance faible doit etre interpretee comme une **tendance probable**, pas comme une certitude. **C'est a l'utilisateur final de prendre la responsabilite** de la decision, en croisant la prediction avec d'autres sources d'information. *Les donnees de la qualite de l'eau ne devraient jamais etre la seule base d'une decision politique : elles eclairent, elles ne tranchent pas.*

### Q9.2 - Comment pouvez-vous predire des phenomenes physiquement complexes avec de la statistique pure ?

Je ne pretends pas **expliquer** la physique sous-jacente, je **modelise sa manifestation observable**. Un modele statistique ne remplace pas un modele hydrogeologique - il le **complete**. C'est l'approche dite **data-driven** : laisser les donnees reveler les regularites sans imposer un modele physique a priori. *La perspective d'un couplage avec un modele physique type SWAT ou MODFLOW est explicitement listee.*

### Q9.3 - Vos resultats sont-ils generalisables a d'autres territoires ?

**En l'etat, non**, parce que les modeles ont ete entraines sur les caracteristiques specifiques du Beauvaisis - aquifere de la craie, agriculture intensive ceriere. **La methodologie, en revanche, est generalisable** : il suffit de relancer le pipeline sur un autre rayon avec les memes APIs publiques. C'est l'un des objectifs du projet : fournir un **template reproductible**.

### Q9.4 - Quel biais pourriez-vous avoir introduit dans le projet ?

J'identifie **trois biais** potentiels.

**Biais de selection** : j'ai choisi 32 parametres parmi les centaines disponibles, en privilegiant ceux les mieux suivis. Les parametres rares mais critiques peuvent etre sous-representes.

**Biais geographique** : 143 stations ne couvrent pas uniformement le territoire. Les zones agricoles intensives sont mieux suivies que les zones forestieres.

**Biais temporel** : la qualite des donnees s'est amelioree avec le temps, ce qui peut donner artificiellement plus de poids aux dernieres annees.

### Q9.5 - Si je vous donne une nouvelle station demain, votre modele fonctionnera-t-il ?

**Pour les modeles globaux, oui** : LightGBM, XGBoost et RandomForest peuvent predire pour une station qu'ils n'ont jamais vue, a condition que les variables stationnelles soient renseignees. **Pour les modeles locaux - Prophet et SARIMA -, non** : ils necessitent un minimum d'historique sur la station (au moins 24 points). C'est un autre argument pour la strategie multi-modeles.

### Q9.6 - N'est-ce pas un projet ingenieurial plutot que scientifique ?

Il y a **les deux dimensions**, et c'est une force.

**Dimension ingenieurial** : pipeline industriel, package installable, dashboard.

**Dimension scientifique** : comparaison rigoureuse de cinq modeles sur 1 119 series, validation walk-forward, indicateur de confiance. *La frontiere entre science et ingenierie est de plus en plus poreuse en science des donnees - et c'est ce qui caracterise un Memoire d'Ingenieur Recherche.*

### Q9.7 - Comment vous positionnez-vous par rapport aux outils existants des agences de l'eau ?

Les agences disposent d'outils de **monitoring** et de **reporting** (Naiades, ADES). **Mais elles ne disposent pas, a ma connaissance, d'outils de prediction multi-modeles industrialises et accessibles au public**. VisEauOise se positionne dans cet espace : un complement open-source aux outils institutionnels, **pas un concurrent**.

### Q9.8 - Avez-vous fait valider vos resultats par un hydrologue ou un acteur du secteur ?

*[Question piege - repondre honnetement.]*

**Pas formellement** dans le cadre du MIR. C'est une limite que j'assume. Une validation par un expert metier - hydrologue, agent d'agence - serait une **etape essentielle** avant tout usage operationnel. *Cette validation sera l'objet d'un futur travail.*

### Q9.9 - Si je vous demande de defendre un seul resultat de votre projet, lequel prenez-vous ?

Le fait que **35 % des 1 119 series ont une confiance haute** sur des predictions a 6 mois. C'est-a-dire que **pour pres de 400 combinaisons station-parametre, mon outil donne une prediction dont l'erreur est inferieure a 10 % de la valeur moyenne**. Sur un domaine ou la prediction etait quasi inexistante avant, c'est un resultat operationnellement utile.

### Q9.10 - Quelle est votre prochaine etape ?

**Trois priorites** par ordre.

D'abord, **integrer les debits hydrologiques** Hub'Eau, qui est la principale variable manquante.

Ensuite, **tester un modele d'ensemble** pondere par MAE pour ameliorer la precision.

Enfin, **etendre a un autre bassin** - probablement l'Aisne - pour valider la generalisation methodologique.

A plus long terme, l'objectif serait une **mise en production** avec refresh mensuel automatise, qui transformerait le projet de recherche en outil operationnel.

---

# Annexe 1 - Strategie de reponse aux questions

## Si je ne connais pas la reponse

> "C'est une question que je n'ai pas explicitement traitee dans le cadre du projet. Voici comment je m'y prendrais pour y repondre : [methodologie en 2-3 phrases]. Ce serait effectivement une perspective interessante."

**Ne jamais inventer une donnee chiffree.** Si on me demande un chiffre que je n'ai pas, dire : "Je n'ai pas ce chiffre en tete, mais l'ordre de grandeur est de [...]".

## Si la question est hostile ou critique

> "Vous avez raison de soulever ce point. Effectivement, [reformulation de la critique]. Voici comment je l'ai gere : [reponse]. Et voici la limite que je reconnais : [limite]."

**Reconnaitre les limites est une force**, pas une faiblesse. Le jury teste l'auto-critique.

## Si la question est trop large ou floue

> "Pour repondre completement, j'aurais besoin de preciser un point : [demande de clarification]. Voulez-vous que je traite [angle 1] ou [angle 2] ?"

## Si on me demande "Pourquoi ne pas avoir fait X ?"

Trois ressorts possibles :

1. **Choix delibere** : "Parce que [raison technique], et le compromis etait que [...]"
2. **Limite de temps** : "Par manque de temps dans le cadre du MIR. C'est explicitement liste dans les perspectives."
3. **Hors scope** : "Parce que cela depasse le cadre que je m'etais fixe. Mon objectif etait [...]"

---

# Annexe 2 - Chiffres-cles a memoriser absolument

| Metrique | Valeur |
|----------|--------|
| Stations Hub'Eau | **143** |
| Parametres | **32** |
| Combinaisons station x parametre | **1 119** |
| Mesures finales | **30 254** |
| Volume brut -> compresse | **17 Go -> 287 Mo** (-98 %) |
| Sources de donnees | **4** (Hub'Eau, Open-Meteo, ADES, SIG) |
| Modeles ML compares | **5** (3 globaux + 2 locaux) |
| Plis backtest | **3** (walk-forward) |
| Horizons | **6 mois (court) / 12 mois (long)** |
| Features par mesure | **~50** |
| Frequence | **mensuelle** |
| Historique | **20 ans (2006-2026)** |
| Rayon zone | **40 km autour de Beauvais** |
| Random seed | **42** |
| Best models | **RF 462 / Prophet 312 / XGB 182 / LGBM 163** |
| Confiance | **Haute 388 / Moyenne 271 / Faible 460** |
| JSON output | **9.6 Mo** |
| Entry points CLI | **8** |
| Temps total pipeline | **~2-3 heures** |

---

# Annexe 3 - Acronymes a maitriser

| Acronyme | Signification |
|----------|---------------|
| **DCE** | Directive Cadre sur l'Eau (2000/60/CE) |
| **OFB** | Office Francais de la Biodiversite |
| **BRGM** | Bureau de Recherches Geologiques et Minieres |
| **ADES** | Acces aux Donnees sur les Eaux Souterraines |
| **SDAGE** | Schema Directeur d'Amenagement et de Gestion des Eaux |
| **STEP** | STation d'EPuration |
| **MAE** | Mean Absolute Error (erreur absolue moyenne) |
| **MAPE** | Mean Absolute Percentage Error |
| **RMSE** | Root Mean Squared Error |
| **CART** | Classification And Regression Trees |
| **GOSS** | Gradient-based One-Side Sampling (LightGBM) |
| **EFB** | Exclusive Feature Bundling (LightGBM) |
| **SARIMA** | Seasonal AutoRegressive Integrated Moving Average |
| **MCMC** | Markov Chain Monte Carlo |
| **NDVI** | Normalized Difference Vegetation Index |
| **NDWI** | Normalized Difference Water Index |
| **CLC** | Corine Land Cover (programme Copernicus) |
| **NGF** | Nivellement General de la France (altitudes) |
| **SEQ-Eau** | Systeme d'Evaluation de la Qualite des Eaux |
| **REACH** | Registration, Evaluation, Authorisation of Chemicals |
| **PEP 621** | Standard Python pour pyproject.toml |
| **CLI** | Command Line Interface |
| **API REST** | Application Programming Interface, style REpresentational State Transfer |
| **JSON** | JavaScript Object Notation |
| **HMR** | Hot Module Replacement |
