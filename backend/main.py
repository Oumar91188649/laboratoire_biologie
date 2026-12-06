from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import sqlite3, json, os, httpx

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(ROOT, "laboratoire.db")

app = FastAPI(title="Laboratoire Biologie API", version="1.0.0",
              description="Documentation pédagogique en hématologie, biochimie et bactériologie.")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"]
)

FICHES = [
{
"id":"HEM001","domaine":"Hématologie","nom":"Numération formule sanguine (NFS)","synonymes":"hémogramme, CBC",
"objectif":"Évaluer les principales populations cellulaires du sang : globules rouges, globules blancs et plaquettes.",
"echantillon":"Sang veineux sur tube EDTA (bouchon violet), homogénéisé par retournements doux.",
"prelevement":"Vérifier l'identité, remplir le tube selon les recommandations du fabricant, éviter les caillots et acheminer rapidement.",
"conservation":"Analyser idéalement rapidement. Les délais et températures doivent suivre la procédure validée du laboratoire et les instructions de l'automate.",
"methode":"Impédance électrique et/ou cytométrie en flux avec mesure photométrique de l'hémoglobine selon l'analyseur.",
"materiel":"Automate d'hématologie, tube EDTA, micropipettes si nécessaire, contrôles internes, EPI.",
"reactifs":"Diluants, lyseurs et réactifs spécifiques de l'automate; contrôles commerciaux adaptés.",
"protocole":"1. Contrôler l'identité et l'intégrité du prélèvement. 2. Homogénéiser doucement. 3. Vérifier les contrôles qualité. 4. Charger l'échantillon selon le manuel de l'automate. 5. Examiner alarmes et histogrammes. 6. Réaliser un frottis si indiqué. 7. Valider selon la procédure locale.",
"parametres":"Hématies (RBC), hémoglobine (Hb), hématocrite (Hct), VGM, TCMH, CCMH, leucocytes (WBC) et formule, plaquettes (PLT).",
"valeurs":"Les intervalles dépendent de l'âge, du sexe, de la grossesse, de l'altitude, de la méthode et du laboratoire. Utiliser impérativement les intervalles validés localement; ne pas interpréter isolément.",
"exemple":"Exemple fictif adulte : Hb 13,5 g/dL; Hct 40 %; VGM 88 fL; leucocytes 6,5 G/L; plaquettes 250 G/L. Cet exemple illustre la présentation d'un compte rendu et ne constitue pas un diagnostic.",
"interpretation":"Une anomalie d'un paramètre doit être interprétée avec les autres indices, les symptômes, l'historique et les intervalles du laboratoire. Les alarmes de l'automate peuvent nécessiter un frottis et une revue biologique.",
"erreurs":"Tube coagulé ou sous-rempli, mauvaise homogénéisation, délai excessif, prélèvement contaminé, contrôle qualité non conforme.",
"qualite":"Effectuer les contrôles internes selon la fréquence définie, suivre les règles Westgard si adoptées, documenter maintenance et étalonnage, participer à une évaluation externe.",
"securite":"Précautions standard : blouse, gants adaptés, protection oculaire si risque de projection, élimination des déchets biologiques dans les filières prévues.",
"loinc":"57021-8","references":"Manuel de l'analyseur utilisé; recommandations locales; LOINC; littérature PubMed."
},
{
"id":"HEM002","domaine":"Hématologie","nom":"Frottis sanguin et formule leucocytaire","synonymes":"frottis périphérique, blood smear",
"objectif":"Observer la morphologie des cellules sanguines et apprécier la répartition des leucocytes.",
"echantillon":"Sang EDTA frais, non coagulé.",
"prelevement":"Prélèvement veineux standard sur EDTA; préparer le frottis sans délai excessif.",
"conservation":"Préparer rapidement le frottis pour limiter les artefacts morphologiques; suivre la procédure locale.",
"methode":"Étalement en lame, coloration de type May-Grünwald-Giemsa ou Wright-Giemsa, lecture microscopique.",
"materiel":"Lames propres, étaleur, microscope optique, huile à immersion, chronomètre, EPI.",
"reactifs":"Colorants validés, tampon au pH recommandé, eau de rinçage.",
"protocole":"1. Déposer une petite goutte près d'une extrémité. 2. Étaler avec une lame inclinée pour obtenir une zone monocellulaire. 3. Sécher à l'air. 4. Fixer/colorer selon la notice du kit. 5. Rincer et sécher. 6. Examiner au faible grossissement puis à immersion. 7. Décrire morphologie et formule selon la procédure validée.",
"parametres":"Qualité de l'étalement, formule leucocytaire, morphologie des hématies, plaquettes, présence éventuelle de cellules anormales.",
"valeurs":"La formule attendue dépend notamment de l'âge. Utiliser les intervalles validés et la nomenclature du laboratoire.",
"exemple":"Exemple fictif : neutrophiles 58 %, lymphocytes 32 %, monocytes 6 %, éosinophiles 3 %, basophiles 1 %. Répartition illustrative uniquement.",
"interpretation":"La lecture morphologique complète la NFS. Toute cellule suspecte ou anomalie significative doit suivre les règles de revue, d'escalade et de validation du laboratoire.",
"erreurs":"Frottis trop épais, coloration précipitée, pH inadéquat, lame sale, séchage insuffisant, zone de lecture inadaptée.",
"qualite":"Vérifier régulièrement les colorations avec témoins, maintenir les microscopes, harmoniser les critères de lecture et organiser des lectures de concordance.",
"securite":"Manipuler les colorants selon leur fiche de sécurité; considérer tout sang comme potentiellement infectieux.",
"loinc":" blood smear morphology - code à confirmer selon l'observation exacte","references":"Procédure locale de morphologie; documentation du colorant; littérature PubMed."
},
{
"id":"BIO001","domaine":"Biochimie","nom":"Glycémie","synonymes":"glucose sanguin, glucose",
"objectif":"Mesurer la concentration de glucose dans le sang.",
"echantillon":"Plasma sur tube inhibiteur de glycolyse ou matrice validée par le laboratoire; sérum possible selon procédure et délai.",
"prelevement":"Le statut à jeun ou non doit être précisé selon la prescription. Éviter le retard de séparation qui favorise la glycolyse.",
"conservation":"Séparer rapidement les cellules du plasma selon la procédure; conditions et délais selon le tube et la méthode.",
"methode":"Méthode enzymatique hexokinase ou glucose oxydase/peroxydase selon l'analyseur.",
"materiel":"Analyseur de biochimie, centrifugeuse, tubes validés, micropipettes, contrôles.",
"reactifs":"Réactif enzymatique glucose, calibrateur, contrôles bas et haut.",
"protocole":"1. Vérifier identité et conditions de prélèvement. 2. Centrifuger selon procédure. 3. Vérifier contrôles et calibration. 4. Charger l'échantillon. 5. Examiner indices d'interférence et alarmes. 6. Valider techniquement puis biologiquement.",
"parametres":"Concentration de glucose, unité généralement mmol/L ou mg/dL.",
"valeurs":"Les seuils diagnostiques dépendent du contexte, du jeûne, de la grossesse et des recommandations en vigueur. Afficher les seuils uniquement après validation par le biologiste et le référentiel choisi.",
"exemple":"Exemple fictif : glucose plasmatique 5,2 mmol/L (environ 94 mg/dL). L'interprétation dépend des conditions de prélèvement et du contexte clinique.",
"interpretation":"Interpréter selon jeûne, symptômes, grossesse, traitement et recommandations nationales/internationales. Un résultat isolé ne suffit pas toujours à établir un diagnostic.",
"erreurs":"Glycolyse avant séparation, mauvais tube, hémolyse ou lipémie selon méthode, contamination par perfusion, défaut de calibration.",
"qualite":"Contrôles internes à plusieurs niveaux, suivi des tendances, calibration et évaluation externe.",
"securite":"Précautions standard et gestion sécurisée des échantillons biologiques.",
"loinc":"2345-7","references":"Notice du réactif; MedlinePlus Connect; recommandations diagnostiques en vigueur."
},
{
"id":"BIO002","domaine":"Biochimie","nom":"Créatinine sanguine","synonymes":"créatininémie",
"objectif":"Mesurer la créatinine pour contribuer à l'évaluation de la fonction rénale.",
"echantillon":"Sérum ou plasma validé par la méthode.",
"prelevement":"Prélèvement veineux; noter les facteurs pertinents selon le contexte (âge, masse musculaire, médicaments).",
"conservation":"Séparation et conservation selon la notice de la méthode et le laboratoire.",
"methode":"Méthode enzymatique ou méthode de Jaffé (réaction picrate alcalin), selon l'analyseur.",
"materiel":"Analyseur de biochimie, centrifugeuse, tubes, contrôles, calibrateurs.",
"reactifs":"Réactifs créatinine adaptés à la méthode, calibrateur et contrôles.",
"protocole":"1. Vérifier prélèvement. 2. Préparer sérum/plasma. 3. Vérifier contrôle qualité. 4. Analyser selon le programme validé. 5. Vérifier interférences et unités. 6. Calculer le DFG estimé uniquement avec une équation validée et les données requises. 7. Valider.",
"parametres":"Créatinine en µmol/L ou mg/dL; DFG estimé si les informations nécessaires sont disponibles.",
"valeurs":"Intervalle de référence propre au laboratoire; dépend de l'âge, du sexe et de la méthode. Le DFG estimé n'est pas une mesure directe.",
"exemple":"Exemple fictif : créatinine 85 µmol/L. Ne pas conclure sur la fonction rénale sans âge, sexe, contexte et estimation du DFG selon une formule validée.",
"interpretation":"La créatinine dépend aussi de la masse musculaire, de l'alimentation et de certains médicaments. Interpréter avec le DFG estimé et le contexte clinique.",
"erreurs":"Interférences analytiques (selon méthode), mauvais échantillon, calibration inadéquate, unités erronées.",
"qualite":"Contrôles internes, calibration, vérification des performances et suivi des interférences.",
"securite":"Précautions standard.",
"loinc":"2160-0","references":"MedlinePlus Connect; notice fabricant; recommandations de laboratoire."
},
{
"id":"BIO003","domaine":"Biochimie","nom":"Transaminases ALAT et ASAT","synonymes":"ALT, AST, TGP, TGO",
"objectif":"Mesurer l'activité enzymatique de l'alanine aminotransférase et de l'aspartate aminotransférase.",
"echantillon":"Sérum ou plasma accepté par la méthode.",
"prelevement":"Prélèvement veineux; éviter l'hémolyse qui peut influencer certains résultats, notamment l'ASAT.",
"conservation":"Séparation et stabilité selon le fabricant et la procédure locale.",
"methode":"Méthodes enzymatiques cinétiques UV, généralement couplées au NADH.",
"materiel":"Analyseur de biochimie, centrifugeuse, contrôles et calibrateurs.",
"reactifs":"Réactifs ALAT/ASAT et cofacteurs selon le kit.",
"protocole":"1. Contrôler le prélèvement et l'indice d'hémolyse. 2. Préparer l'échantillon. 3. Vérifier CQ. 4. Lancer les dosages séparément ou en panel. 5. Vérifier unités et limites analytiques. 6. Valider selon les règles du laboratoire.",
"parametres":"Activité ALAT et ASAT, généralement U/L à une température définie.",
"valeurs":"Intervalles dépendants de la méthode, de la température, de l'âge et du laboratoire.",
"exemple":"Exemple fictif : ALAT 24 U/L; ASAT 22 U/L. Valeurs illustratives, sans seuil universel.",
"interpretation":"Interprétation avec les autres paramètres hépatiques, le contexte, les médicaments et l'éventuelle atteinte musculaire. Le rapport ASAT/ALAT ne se suffit pas à lui-même.",
"erreurs":"Hémolyse, mauvaise conservation, interférence médicamenteuse ou analytique, température non maîtrisée.",
"qualite":"Contrôles internes, calibration et vérification des performances selon le système analytique.",
"securite":"Précautions standard.",
"loinc":"1742-6 (ALAT); 1920-8 (ASAT)","references":"Notice du réactif; documentation du laboratoire."
},
{
"id":"BAC001","domaine":"Bactériologie","nom":"Examen cytobactériologique des urines (ECBU)","synonymes":"culture urinaire, urine culture",
"objectif":"Rechercher et caractériser une infection urinaire en associant examen direct, quantification et culture.",
"echantillon":"Urines recueillies dans un flacon stérile, selon le protocole de recueil.",
"prelevement":"Expliquer le recueil; privilégier milieu de jet après toilette selon protocole; acheminer rapidement ou utiliser un dispositif de conservation validé.",
"conservation":"Délai et température selon les recommandations locales et le contenant utilisé; documenter tout retard.",
"methode":"Examen macroscopique, cytologie selon équipement, ensemencement quantitatif sur milieux adaptés, incubation et identification.",
"materiel":"Anse calibrée, boîtes de Pétri, étuve/incubateur, microscope, matériel d'identification, EPI et poste de sécurité adapté.",
"reactifs":"Milieux de culture validés (ex. gélose chromogène ou milieux usuels), colorants de Gram, réactifs d'identification.",
"protocole":"1. Vérifier identité, heure et conditions du prélèvement. 2. Examiner l'échantillon. 3. Réaliser l'examen direct selon procédure. 4. Ensemencer avec une anse calibrée selon procédure validée. 5. Incuber dans les conditions validées. 6. Lire croissance et quantification. 7. Identifier les isolats pertinents. 8. Réaliser antibiogramme si indiqué. 9. Interpréter selon critères actuels.",
"parametres":"Leucocyturie, bactériurie/quantification, morphotypes, identification et antibiogramme si nécessaire.",
"valeurs":"Les seuils de significativité dépendent du contexte clinique, du mode de prélèvement, du germe et des recommandations en vigueur. Pas de seuil unique applicable à tous.",
"exemple":"Cas pédagogique fictif : prélèvement correctement recueilli, croissance prédominante d'un seul morphotype et leucocyturie. La conclusion exige quantification, identification, contexte et critères validés.",
"interpretation":"Distinguer infection, colonisation et contamination. Tenir compte des symptômes, du type de patient, du prélèvement et des recommandations locales.",
"erreurs":"Prélèvement contaminé, transport tardif, récipient non stérile, anse non calibrée, milieu périmé, incubation incorrecte.",
"qualite":"Contrôler lots et stérilité des milieux, températures d'incubation, souches de contrôle, traçabilité et participation à l'évaluation externe.",
"securite":"Manipuler les cultures comme potentiellement infectieuses; appliquer les procédures de biosécurité, désinfection et élimination des déchets. Les manipulations doivent être réalisées par du personnel formé dans un laboratoire adapté.",
"loinc":"630-4","references":"Procédures microbiologiques validées; recommandations EUCAST/CLSI en vigueur; documentation des milieux."
},
{
"id":"BAC002","domaine":"Bactériologie","nom":"Coloration de Gram","synonymes":"Gram stain",
"objectif":"Différencier les bactéries selon leur comportement tinctorial et apprécier leur morphologie et leur arrangement.",
"echantillon":"Prélèvement adapté au site (pus, liquide, expectoration, culture, etc.) selon procédure.",
"prelevement":"Le type de prélèvement, la qualité et le site anatomique doivent être documentés.",
"conservation":"Dépend du prélèvement; préparer et traiter selon les délais validés.",
"methode":"Coloration différentielle : violet de cristal, mordançage à l'iode, décoloration contrôlée, contre-coloration.",
"materiel":"Lames, microscope, bec ou dispositif de fixation conforme, chronomètre, EPI.",
"reactifs":"Violet de cristal, solution iodée, décolorant, safranine ou fuchsine selon kit.",
"protocole":"1. Préparer un frottis mince. 2. Sécher et fixer selon procédure. 3. Appliquer le colorant primaire. 4. Ajouter le mordant. 5. Décolorer de façon contrôlée. 6. Contre-colorer. 7. Rincer, sécher et examiner à immersion. Les temps exacts suivent la notice du kit validé.",
"parametres":"Gram positif ou négatif, morphologie (coques/bacilles), arrangement, abondance et cellules inflammatoires.",
"valeurs":"Résultat descriptif qualitatif; l'interprétation dépend du site et de la qualité du prélèvement.",
"exemple":"Exemple fictif : nombreux leucocytes et cocci Gram positifs en amas. Cela oriente la suite des examens sans identifier à lui seul l'espèce.",
"interpretation":"La coloration oriente l'identification et la prise en charge, mais ne remplace ni la culture ni les méthodes d'identification.",
"erreurs":"Frottis trop épais, décoloration excessive ou insuffisante, culture âgée, réactifs altérés, fixation inadéquate.",
"qualite":"Utiliser des témoins Gram positif et Gram négatif, vérifier les réactifs et documenter les contrôles.",
"securite":"Port des EPI et manipulation prudente des prélèvements; certains solvants sont inflammables ou irritants.",
"loinc":"5792-7","references":"Manuel de microbiologie clinique; notice du kit de coloration."
},
{
"id":"BAC003","domaine":"Bactériologie","nom":"Antibiogramme par diffusion en gélose","synonymes":"méthode des disques, Kirby-Bauer",
"objectif":"Évaluer in vitro la sensibilité d'une souche bactérienne à des agents antimicrobiens.",
"echantillon":"Souche bactérienne pure et identifiée, issue d'un prélèvement clinique pertinent.",
"prelevement":"La qualité du prélèvement primaire conditionne la pertinence du résultat; suivre la procédure de culture et d'identification.",
"conservation":"Conserver la souche selon les procédures validées; éviter les repiquages non maîtrisés.",
"methode":"Diffusion de disques d'antibiotiques sur gélose standardisée, mesure des diamètres et interprétation selon EUCAST ou CLSI en vigueur.",
"materiel":"Gélose standardisée, disques antibiotiques, écouvillons, étalon de turbidité, incubateur, pied à coulisse.",
"reactifs":"Disques d'antibiotiques conservés selon fabricant; milieux et souches de contrôle qualité.",
"protocole":"1. Confirmer pureté et identification. 2. Préparer l'inoculum selon standard en vigueur. 3. Ensemencer uniformément la gélose appropriée. 4. Déposer les disques selon espacement normalisé. 5. Incuber selon organisme et référentiel. 6. Mesurer les diamètres. 7. Interpréter avec les tables EUCAST/CLSI actuelles et les règles spécifiques. 8. Valider et signaler les limites.",
"parametres":"Diamètres d'inhibition en mm; catégories cliniques selon référentiel (S/I/R ou catégories en vigueur).",
"valeurs":"Les seuils ne sont pas universels : ils changent selon espèce, antibiotique, dose, méthode et version annuelle du référentiel. Ne jamais utiliser une table ancienne.",
"exemple":"Exemple pédagogique fictif : un diamètre mesuré ne peut être classé S/I/R qu'après consultation de la table officielle correspondant à l'espèce, l'antibiotique et la version actuelle.",
"interpretation":"L'antibiogramme in vitro ne garantit pas à lui seul le succès thérapeutique. Tenir compte du site infectieux, des doses, des mécanismes de résistance et des recommandations.",
"erreurs":"Inoculum incorrect, gélose inadaptée, disques mal conservés, délai/atmosphère/température non conformes, culture non pure.",
"qualite":"Souches de contrôle recommandées par EUCAST/CLSI, vérification des diamètres attendus, traçabilité des lots et version du référentiel.",
"securite":"Réservé au personnel formé dans un laboratoire disposant des équipements et procédures de biosécurité appropriés.",
"loinc":"19000-9","references":"EUCAST (tables et méthodes en vigueur); CLSI M02/M100 (édition applicable); procédures locales."
}
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.execute("""CREATE TABLE IF NOT EXISTS fiches (
        id TEXT PRIMARY KEY, domaine TEXT NOT NULL, nom TEXT NOT NULL,
        contenu TEXT NOT NULL
    )""")
    count = conn.execute("SELECT COUNT(*) FROM fiches").fetchone()[0]
    if count == 0:
        for f in FICHES:
            conn.execute("INSERT INTO fiches(id,domaine,nom,contenu) VALUES(?,?,?,?)",
                         (f["id"], f["domaine"], f["nom"], json.dumps(f, ensure_ascii=False)))
    conn.commit()
    conn.close()


EXTRA_FICHES = [
  {
    "id": "HEM003",
    "domaine": "Hématologie",
    "nom": "Vitesse de sédimentation (VS)",
    "synonymes": "ESR, sédimentation érythrocytaire",
    "objectif": "Mesurer la vitesse de sédimentation des globules rouges dans un tube vertical pendant une durée définie.",
    "echantillon": "Sang total anticoagulé avec le système spécifiquement validé (méthode Westergren ou système automatisé compatible).",
    "prelevement": "Respecter le tube, le rapport sang/anticoagulant et les consignes du fabricant. Mélanger doucement et éviter les caillots.",
    "conservation": "Analyser dans le délai et les conditions spécifiés par la méthode. Les délais peuvent modifier le résultat.",
    "methode": "Méthode de Westergren de référence ou méthode automatisée corrélée et validée.",
    "materiel": "Tube ou pipette graduée adaptée, support vertical, chronomètre ou automate, EPI.",
    "reactifs": "Anticoagulant et consommables correspondant au système choisi.",
    "protocole": "Appliquer exclusivement la procédure validée du dispositif : vérifier l'identité et l'intégrité du prélèvement, homogénéiser, charger le système, respecter la verticalité et le temps prescrits, lire et enregistrer le résultat. Les détails opératoires dépendent du dispositif et de la méthode.",
    "parametres": "Distance de sédimentation en mm à une heure, selon la méthode.",
    "valeurs": "Les intervalles dépendent de l'âge, du sexe, de la grossesse, de la méthode et du laboratoire. Utiliser les intervalles validés localement.",
    "exemple": "Exemple fictif : VS à 1 h = 18 mm. La valeur isolée ne permet pas d'établir une cause d'inflammation.",
    "interpretation": "Marqueur non spécifique influencé par de nombreux facteurs. Interpréter avec la clinique et d'autres marqueurs inflammatoires.",
    "erreurs": "Tube incliné, vibration, température non maîtrisée, caillot, mauvais rapport anticoagulant/sang, délai excessif.",
    "qualite": "Contrôles de procédure, vérification de la verticalité, maintenance et comparaison périodique avec la méthode de référence.",
    "securite": "Précautions standard pour tout prélèvement sanguin.",
    "loinc": "4537-7",
    "references": "ICSH; notice du système utilisé; procédure qualité du laboratoire."
  },
  {
    "id": "HEM004",
    "domaine": "Hématologie",
    "nom": "Réticulocytes",
    "synonymes": "numération des réticulocytes",
    "objectif": "Quantifier les globules rouges jeunes afin d'apprécier la réponse érythropoïétique de la moelle osseuse.",
    "echantillon": "Sang total EDTA.",
    "prelevement": "Prélèvement veineux standard, tube correctement rempli et homogénéisé.",
    "conservation": "Respecter la stabilité indiquée par l'automate ou le kit; analyser rapidement selon la procédure locale.",
    "methode": "Coloration supravitale manuelle ou détection automatisée par fluorochromie/cytométrie selon l'équipement.",
    "materiel": "Automate d'hématologie ou microscope, lames, matériel de coloration, contrôles.",
    "reactifs": "Colorant supravital pour méthode manuelle ou réactifs propriétaires de l'automate.",
    "protocole": "Vérifier le prélèvement et les contrôles; effectuer la mesure selon le mode opératoire du système; vérifier les alarmes; exprimer le résultat en pourcentage et, si disponible, en valeur absolue; appliquer les règles de validation.",
    "parametres": "Pourcentage de réticulocytes, nombre absolu, fraction de réticulocytes immatures selon l'appareil.",
    "valeurs": "Intervalles dépendants de l'âge et de la méthode; privilégier la valeur absolue et les intervalles du laboratoire.",
    "exemple": "Exemple fictif : réticulocytes 1,2 %. L'interprétation nécessite de connaître le nombre d'hématies et le contexte de l'anémie éventuelle.",
    "interpretation": "Une réponse réticulocytaire adaptée ou insuffisante s'interprète avec l'hémoglobine, le contexte clinique et les indices érythrocytaires.",
    "erreurs": "Échantillon vieilli, mauvais mélange, coloration inadéquate, confusion pourcentage/valeur absolue.",
    "qualite": "Contrôles internes, vérification microscopique périodique si nécessaire, suivi des performances analytiques.",
    "securite": "Précautions standard.",
    "loinc": "14196-0",
    "references": "ICSH; manuel de l'automate; littérature hématologique."
  },
  {
    "id": "BIO004",
    "domaine": "Biochimie",
    "nom": "Urée sanguine",
    "synonymes": "urée plasmatique, BUN",
    "objectif": "Mesurer l'urée, produit du métabolisme azoté, pour contribuer à l'évaluation rénale et métabolique.",
    "echantillon": "Sérum ou plasma selon la méthode.",
    "prelevement": "Prélèvement veineux; documenter le contexte clinique et les conditions pertinentes.",
    "conservation": "Séparation et stabilité selon le fabricant et la procédure du laboratoire.",
    "methode": "Méthode enzymatique à l'uréase, avec détection couplée (par exemple GLDH) selon l'analyseur.",
    "materiel": "Analyseur de biochimie, centrifugeuse, tubes, calibrateurs et contrôles.",
    "reactifs": "Réactifs uréase et système de détection adapté à la méthode.",
    "protocole": "Vérifier échantillon, contrôler l'indice d'interférence, préparer le sérum/plasma, vérifier CQ et calibration, effectuer l'analyse, contrôler unités et cohérence, puis valider.",
    "parametres": "Urée en mmol/L ou mg/dL; attention à la distinction entre urée et azote uréique sanguin (BUN).",
    "valeurs": "Intervalle propre au laboratoire et à la méthode; ne pas confondre les unités ni urée et BUN.",
    "exemple": "Exemple fictif : urée 5,0 mmol/L. L'interprétation se fait avec la créatinine, le DFG estimé, l'hydratation et le contexte.",
    "interpretation": "Influencée par la fonction rénale, l'hydratation, l'apport protéique, le catabolisme et certaines situations physiologiques.",
    "erreurs": "Confusion d'unités, échantillon inadéquat, calibration, interférences propres au réactif.",
    "qualite": "Contrôles internes à plusieurs niveaux, calibration, suivi des lots et évaluation externe.",
    "securite": "Précautions standard.",
    "loinc": " eg.  urea nitrogen 3094-0; vérifier l'analyte et la matrice",
    "references": "Notice fabricant; recommandations de biochimie clinique."
  },
  {
    "id": "BIO005",
    "domaine": "Biochimie",
    "nom": "Bilirubine totale et conjuguée",
    "synonymes": "bilirubinémie, bilirubine directe et totale",
    "objectif": "Quantifier les fractions de bilirubine pour contribuer à l'exploration d'un ictère et du métabolisme hépatobiliaire.",
    "echantillon": "Sérum ou plasma validé par la méthode.",
    "prelevement": "Prélèvement veineux; protéger l'échantillon de la lumière si requis par la méthode.",
    "conservation": "Respecter les conditions de protection contre la lumière et les délais spécifiés par le fabricant.",
    "methode": "Méthode diazo ou méthode enzymatique selon l'analyseur.",
    "materiel": "Analyseur de biochimie, centrifugeuse, tubes adaptés, protection contre la lumière si nécessaire.",
    "reactifs": "Réactifs de bilirubine totale et directe, calibrateurs, contrôles.",
    "protocole": "Vérifier identité, intégrité et exposition lumineuse; préparer l'échantillon; vérifier CQ; réaliser les dosages selon les notices; contrôler unités et indices d'interférence; valider.",
    "parametres": "Bilirubine totale et directe/conjuguée; la fraction indirecte peut être calculée selon la méthode et les unités compatibles.",
    "valeurs": "Intervalles propres au laboratoire; interprétation spécifique chez le nouveau-né et l'adulte.",
    "exemple": "Exemple fictif adulte : bilirubine totale 12 µmol/L, directe 3 µmol/L. Ne pas transposer ces valeurs à un nouveau-né.",
    "interpretation": "Interpréter avec ALAT, ASAT, phosphatases alcalines, GGT, hémolyse et contexte clinique.",
    "erreurs": "Photodégradation, hémolyse ou lipémie selon méthode, délai et conservation inadéquats.",
    "qualite": "Contrôles internes, calibration et surveillance des interférences.",
    "securite": "Précautions standard.",
    "loinc": "1975-2 (bilirubine totale); 1968-7 (bilirubine directe)",
    "references": "Notice fabricant; recommandations de biochimie clinique."
  },
  {
    "id": "BIO006",
    "domaine": "Biochimie",
    "nom": "Profil lipidique",
    "synonymes": "cholestérol total, HDL, LDL, triglycérides",
    "objectif": "Mesurer les lipides circulants afin de contribuer à l'évaluation du risque cardiovasculaire.",
    "echantillon": "Sérum ou plasma selon la méthode et les recommandations applicables.",
    "prelevement": "Noter les conditions de prélèvement; le jeûne n'est pas systématiquement requis pour tous les profils, suivre la prescription et les recommandations locales.",
    "conservation": "Séparation et conservation selon la stabilité documentée pour chaque analyte.",
    "methode": "Dosages enzymatiques colorimétriques pour cholestérol et triglycérides; HDL/LDL directs ou LDL calculé selon formule validée.",
    "materiel": "Analyseur de biochimie, centrifugeuse, tubes, calibrateurs et contrôles.",
    "reactifs": "Réactifs enzymatiques pour cholestérol total, HDL et triglycérides; calibrateurs/contrôles.",
    "protocole": "Vérifier les conditions de prélèvement et la méthode; préparer l'échantillon; contrôler CQ; doser les analytes; calculer LDL uniquement si la formule est appropriée aux concentrations et unités; signaler la méthode.",
    "parametres": "Cholestérol total, HDL-C, triglycérides, LDL-C mesuré ou estimé, non-HDL si utilisé.",
    "valeurs": "Les objectifs lipidiques sont liés au risque cardiovasculaire global et aux recommandations; ne pas présenter une cible unique comme universelle.",
    "exemple": "Exemple fictif : CT 4,6 mmol/L; HDL-C 1,3 mmol/L; TG 1,1 mmol/L. L'évaluation du LDL et du risque dépend de la formule, des unités et du contexte.",
    "interpretation": "Interpréter selon le risque cardiovasculaire, les antécédents, le diabète, les traitements et les recommandations actualisées.",
    "erreurs": "Jeûne/repas non documenté si pertinent, formule LDL inadaptée, unités incohérentes, interférences analytiques.",
    "qualite": "Contrôles multi-niveaux, vérification des calculs, validation de la formule et suivi des performances.",
    "securite": "Précautions standard.",
    "loinc": "2093-3 (cholestérol total); 2085-9 (HDL); 2571-8 (triglycérides)",
    "references": "Recommandations cardiovasculaires en vigueur; notice fabricant."
  },
  {
    "id": "BAC004",
    "domaine": "Bactériologie",
    "nom": "Hémoculture — principes et interprétation",
    "synonymes": "blood culture",
    "objectif": "Détecter la présence de microorganismes dans le sang dans un contexte de suspicion d'infection sanguine.",
    "echantillon": "Sang prélevé aseptiquement dans des flacons d'hémoculture adaptés au patient et au système.",
    "prelevement": "Prélèvement réalisé par personnel formé, avec antisepsie rigoureuse, identification des sites et horaires, et volume conforme au protocole clinique local.",
    "conservation": "Acheminement rapide et mise en incubation selon les instructions du système; ne pas réfrigérer sauf indication explicite du fabricant.",
    "methode": "Système automatisé de détection de croissance, puis examen direct, sous-culture, identification et antibiogramme si indiqué.",
    "materiel": "Flacons compatibles, système automatisé, matériel de prélèvement aseptique, poste de sécurité microbiologique selon évaluation du risque.",
    "reactifs": "Flacons de culture adaptés, colorants de Gram, milieux de sous-culture et réactifs d'identification.",
    "protocole": "Cette fiche décrit le flux général, pas un mode opératoire universel : vérifier l'identification et la conformité des flacons; enregistrer les données de prélèvement; charger selon les instructions du système; traiter toute alerte positive selon la procédure de biosécurité; réaliser Gram, sous-culture et identification dans un laboratoire habilité.",
    "parametres": "Flacon positif/négatif dans les limites du système, délai de positivité, morphologie au Gram, identification et antibiogramme.",
    "valeurs": "Résultat qualitatif; la signification dépend du microorganisme, du nombre de flacons positifs, des sites, du délai et du contexte.",
    "exemple": "Cas fictif : un flacon signale une croissance et le Gram montre des cocci. Le résultat préliminaire doit être communiqué selon la procédure; l'identification et la confirmation suivent.",
    "interpretation": "Différencier pathogène probable et contaminant possible selon espèce, nombre de séries, prélèvement et contexte. Ne jamais conclure sur un seul élément isolé.",
    "erreurs": "Contamination cutanée, volume insuffisant, délai de transport, flacon inadapté, mauvaise traçabilité.",
    "qualite": "Suivre les taux de contamination, les délais de rendu, la traçabilité, la surveillance des systèmes et les procédures de contrôle.",
    "securite": "Les flacons positifs peuvent présenter un risque biologique accru. Manipulation réservée au personnel formé, avec confinement et équipements adaptés.",
    "loinc": "58410-2",
    "references": "Manuels de microbiologie clinique; recommandations nationales; notice du système d'hémoculture."
  },
  {
    "id": "BAC005",
    "domaine": "Bactériologie",
    "nom": "Culture et identification bactérienne — notions générales",
    "synonymes": "culture bactérienne, identification microbienne",
    "objectif": "Obtenir une croissance microbienne contrôlée à partir d'un prélèvement et identifier les microorganismes pertinents.",
    "echantillon": "Prélèvement clinique approprié au site, recueilli et transporté selon une procédure validée.",
    "prelevement": "Choisir le contenant et le transport selon le site et l'examen demandé; documenter l'origine anatomique et les conditions.",
    "conservation": "Dépend du type de prélèvement et des microorganismes recherchés; se référer aux procédures validées.",
    "methode": "Examen direct, culture sur milieux appropriés, observation des caractères culturaux, tests biochimiques ou systèmes automatisés/MALDI-TOF selon disponibilité.",
    "materiel": "Milieux validés, incubateur, microscope, système d'identification, consommables stériles et équipements de biosécurité.",
    "reactifs": "Milieux de culture, colorants, réactifs d'identification et contrôles adaptés.",
    "protocole": "Décrire la chaîne analytique : réception et critères d'acceptation; examen direct adapté; choix des milieux selon prélèvement et demande; incubation selon procédures validées; lecture des cultures; sélection des colonies pertinentes; identification par méthode validée; interprétation avec le site et la clinique.",
    "parametres": "Présence/absence de croissance, morphotypes, abondance selon méthode, identification au niveau validé.",
    "valeurs": "Résultat descriptif; la pertinence clinique est spécifique au site et au type de prélèvement.",
    "exemple": "Exemple fictif : prélèvement de plaie avec croissance mixte. L'interprétation tient compte de la qualité du prélèvement, des germes dominants et des signes inflammatoires.",
    "interpretation": "Distinguer flore commensale, colonisation, contamination et infection; un isolat ne doit pas être interprété hors contexte.",
    "erreurs": "Prélèvement inadapté, transport inadéquat, milieux non adaptés, culture mixte mal interprétée, contamination croisée.",
    "qualite": "Contrôle des milieux et réactifs, souches de référence, traçabilité, audits de lecture et suivi des contaminations.",
    "securite": "Appliquer l'évaluation du risque biologique et les procédures de confinement; les cultures inconnues sont manipulées uniquement par du personnel habilité.",
    "loinc": "Dépend du prélèvement et de l'observation",
    "references": "Manuels de microbiologie clinique; procédures locales; recommandations de biosécurité."
  },
  {
    "id": "BAC006",
    "domaine": "Bactériologie",
    "nom": "Examen bactériologique des prélèvements respiratoires",
    "synonymes": "examen des expectorations, culture respiratoire",
    "objectif": "Évaluer la qualité d'un prélèvement respiratoire, rechercher des microorganismes et interpréter la culture dans son contexte.",
    "echantillon": "Expectoration ou prélèvement respiratoire approprié, selon la situation et le protocole.",
    "prelevement": "Recueil guidé dans un récipient stérile; préciser le type exact de prélèvement et éviter la contamination salivaire lorsque pertinent.",
    "conservation": "Transport rapide; conditions spécifiques selon le prélèvement et les microorganismes recherchés.",
    "methode": "Examen macroscopique, examen direct coloré, appréciation de la qualité cytologique, culture sur milieux sélectionnés selon la demande.",
    "materiel": "Microscope, lames, colorants, milieux validés, incubateur, matériel de culture et EPI.",
    "reactifs": "Coloration de Gram, milieux adaptés et réactifs d'identification.",
    "protocole": "Réceptionner et vérifier le type de prélèvement; évaluer sa qualité selon critères validés; réaliser l'examen direct; ensemencer selon le protocole du laboratoire; incuber selon les méthodes validées; identifier les isolats pertinents; interpréter avec le contexte clinique.",
    "parametres": "Qualité cytologique, cellules inflammatoires, cellules épithéliales, morphotypes, croissance et identification.",
    "valeurs": "Critères de qualité et de significativité propres au prélèvement et au laboratoire.",
    "exemple": "Cas fictif : prélèvement riche en cellules épithéliales squameuses. Il peut être jugé de qualité insuffisante selon les critères du laboratoire et conduire à demander un nouvel échantillon.",
    "interpretation": "Les voies respiratoires peuvent héberger une flore; distinguer colonisation et infection. Les critères dépendent du prélèvement et du patient.",
    "erreurs": "Salive au lieu d'expectoration profonde, retard de transport, prélèvement mal identifié, interprétation d'une flore comme pathogène.",
    "qualite": "Critères d'acceptation documentés, contrôle des milieux, traçabilité et revue des résultats discordants.",
    "securite": "Précautions standard et mesures renforcées selon le risque infectieux; personnel formé uniquement.",
    "loinc": "Dépend du prélèvement",
    "references": "Manuels de microbiologie clinique; procédures locales et recommandations en vigueur."
  }
]

def enrich_db():
    conn = db()
    for f in EXTRA_FICHES:
        conn.execute(
            "INSERT OR IGNORE INTO fiches(id,domaine,nom,contenu) VALUES(?,?,?,?)",
            (f["id"], f["domaine"], f["nom"], json.dumps(f, ensure_ascii=False))
        )
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup():
    init_db()
    enrich_db()

@app.get("/")
def home():
    return {"application":"Laboratoire Biologie","status":"ok",
            "documentation":"/docs","endpoints":["/api/fiches","/api/fiches/{id}",
            "/api/recherche","/api/externe/medlineplus","/api/externe/pubmed"]}

@app.get("/api/fiches")
def liste_fiches(domaine: Optional[str] = None):
    conn = db()
    if domaine and domaine != "Tous":
        rows = conn.execute("SELECT contenu FROM fiches WHERE domaine=? ORDER BY nom",(domaine,)).fetchall()
    else:
        rows = conn.execute("SELECT contenu FROM fiches ORDER BY domaine,nom").fetchall()
    conn.close()
    return [json.loads(r["contenu"]) for r in rows]

@app.get("/api/fiches/{fiche_id}")
def fiche_detail(fiche_id: str):
    conn = db()
    row = conn.execute("SELECT contenu FROM fiches WHERE id=?",(fiche_id,)).fetchone()
    conn.close()
    if not row: raise HTTPException(404, "Fiche introuvable")
    return json.loads(row["contenu"])

@app.get("/api/recherche")
def recherche(q: str = Query(..., min_length=2)):
    ql = q.lower()
    conn = db()
    rows = conn.execute("SELECT contenu FROM fiches").fetchall()
    conn.close()
    results=[]
    for r in rows:
        f=json.loads(r["contenu"])
        if ql in " ".join(str(v) for v in f.values()).lower():
            results.append(f)
    return results

@app.get("/api/externe/medlineplus")
async def medlineplus(loinc: str = Query(..., description="Code LOINC de l'examen")):
    # MedlinePlus Connect répond seulement lorsqu'un code LOINC correspond à une page disponible.
    url = "https://connect.medlineplus.gov/service"
    params = {
        "mainSearchCriteria.v.cs":"2.16.840.1.113883.6.1",
        "mainSearchCriteria.v.c":loinc,
        "knowledgeResponseType":"application/json",
        "informationRecipient.languageCode.c":"en"
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r=await client.get(url,params=params)
            r.raise_for_status()
            return {"source":"MedlinePlus.gov","loinc":loinc,"result":r.json()}
    except httpx.HTTPError as e:
        raise HTTPException(502, f"Service MedlinePlus indisponible : {str(e)}")

@app.get("/api/externe/pubmed")
async def pubmed(q: str = Query(..., min_length=3), limit: int = 8):
    # NCBI E-utilities : recherche de références PubMed, sans génération automatique de contenu.
    limit=max(1,min(limit,20))
    base="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            s=await client.get(base+"esearch.fcgi",params={
                "db":"pubmed","term":q,"retmode":"json","retmax":limit
            })
            s.raise_for_status()
            ids=s.json().get("esearchresult",{}).get("idlist",[])
            if not ids: return {"source":"NCBI PubMed","query":q,"articles":[]}
            f=await client.get(base+"esummary.fcgi",params={
                "db":"pubmed","id":",".join(ids),"retmode":"json"
            })
            f.raise_for_status()
            data=f.json().get("result",{})
            articles=[]
            for pid in ids:
                item=data.get(pid,{})
                articles.append({
                    "pmid":pid,"title":item.get("title",""),
                    "date":item.get("pubdate",""),
                    "journal":item.get("fulljournalname",""),
                    "url":f"https://pubmed.ncbi.nlm.nih.gov/{pid}/"
                })
            return {"source":"NCBI PubMed","query":q,"articles":articles}
    except httpx.HTTPError as e:
        raise HTTPException(502, f"Service PubMed indisponible : {str(e)}")

class FicheInput(BaseModel):
    domaine: str
    nom: str
    contenu: dict

@app.post("/api/fiches")
def creer_fiche(payload: FicheInput):
    if payload.domaine not in ["Hématologie","Biochimie","Bactériologie"]:
        raise HTTPException(400,"Domaine non autorisé")
    fiche=dict(payload.contenu)
    fiche["id"]=fiche.get("id") or ("USR"+str(abs(hash(payload.nom))%100000))
    fiche["domaine"]=payload.domaine
    fiche["nom"]=payload.nom
    conn=db()
    try:
        conn.execute("INSERT INTO fiches(id,domaine,nom,contenu) VALUES(?,?,?,?)",
                     (fiche["id"],fiche["domaine"],fiche["nom"],json.dumps(fiche,ensure_ascii=False)))
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(409,"Cet identifiant existe déjà")
    finally:
        conn.close()
    return fiche


@app.get("/api/guide")
def guide():
    return {
      "application": "BioLab — Manuel scientifique de formation",
      "domaines": {
        "Hématologie": ["Bases de l'hématopoïèse", "Éléments figurés du sang", "Hémogramme", "Morphologie", "Hémostase"],
        "Biochimie": ["Pré-analytique", "Méthodes photométriques", "Méthodes enzymatiques", "Fonction rénale", "Fonction hépatique", "Métabolisme glucidique et lipidique"],
        "Bactériologie": ["Prélèvements et transport", "Examen direct", "Culture", "Identification", "Antibiogramme", "Interprétation"]
      },
      "avertissement": "Manuel pédagogique. Toute procédure réelle doit être validée localement par un biologiste responsable."
    }
