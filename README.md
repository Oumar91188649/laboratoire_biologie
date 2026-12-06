# BioLab — Application de documentation des analyses biologiques

Application pédagogique en HTML, CSS, JavaScript, Python (FastAPI) et SQLite. Aucun Django et aucune intelligence artificielle.

## Contenu initial
- Hématologie : NFS, frottis sanguin
- Biochimie : glycémie, créatinine, ALAT/ASAT
- Bactériologie : ECBU, coloration de Gram, antibiogramme

Chaque fiche comprend objectif, prélèvement, conservation, méthode, matériel, réactifs, étapes pratiques, paramètres, valeurs de référence (avec avertissements), exemple pédagogique, interprétation, erreurs, contrôle qualité et sécurité.

## 1. Installation (Windows)

Installer Python 3.10 ou supérieur. Ouvrir le dossier du projet dans VS Code.

Dans le terminal :

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Si `py` ne fonctionne pas, essayer `python` à la place.

## 2. Démarrer le serveur Python

Depuis le dossier racine `laboratoire_biologie` :

```bash
uvicorn backend.main:app --reload
```

L'API sera disponible à :
- API : http://127.0.0.1:8000
- Documentation interactive : http://127.0.0.1:8000/docs

La base SQLite `backend/laboratoire.db` est créée automatiquement au premier démarrage.

## 3. Ouvrir l'interface

Ouvrir `frontend/index.html` dans Edge ou Chrome. Pour un meilleur confort, l'extension VS Code Live Server peut servir le dossier `frontend`.

## 4. API disponibles

- `GET /api/fiches` : toutes les fiches
- `GET /api/fiches?domaine=Hématologie` : filtrer par domaine
- `GET /api/fiches/HEM001` : détail d'une fiche
- `GET /api/recherche?q=glucose` : recherche
- `POST /api/fiches` : ajouter une fiche au format JSON
- `GET /api/externe/pubmed?q=blood%20smear` : rechercher des publications via NCBI PubMed
- `GET /api/externe/medlineplus?loinc=2345-7` : rechercher une ressource associée à un code LOINC

## 5. API externes utilisées

- NCBI E-utilities / PubMed : https://www.ncbi.nlm.nih.gov/home/develop/api/
- MedlinePlus Connect : https://medlineplus.gov/medlineplus-connect/web-service/
- LOINC : https://loinc.org/

MedlinePlus Connect nécessite un code LOINC et ne possède pas nécessairement une page pour chaque examen. Le service LOINC FHIR peut demander une authentification. L'interface signale les indisponibilités au lieu d'inventer des résultats.

## Avertissement médical et qualité

Ce projet est un socle pédagogique et un prototype logiciel, pas un système de laboratoire accrédité ni un dispositif de diagnostic. Les protocoles, temps, températures, milieux, critères d'interprétation, intervalles de référence et seuils doivent être vérifiés et approuvés par le biologiste responsable, selon les notices fabricants, les procédures locales et les référentiels en vigueur. Les exemples sont fictifs. Ne pas utiliser ces fiches seules pour prendre une décision clinique ou thérapeutique.

Avant une utilisation réelle, ajouter au minimum : authentification et rôles, journal d'audit, sauvegardes, chiffrement, gestion des patients et prélèvements, traçabilité des réactifs/lot, contrôle d'accès, validation biologique, gestion des versions des référentiels et tests de sécurité.


## Orientation pédagogique — version enrichie
Cette version est exclusivement un manuel scientifique de formation et de consultation. Elle ne gère ni patients, ni dossiers médicaux, ni prélèvements de routine, ni résultats cliniques, ni facturation.

Le catalogue enrichi comprend 16 fiches initiales/enrichies couvrant les trois domaines. Le programme de formation expose les thèmes fondamentaux à étudier. Les fiches sont des supports d'apprentissage : les valeurs de référence, méthodes, milieux, critères et conditions doivent être vérifiés dans les références et procédures professionnelles à jour.

Les API externes (PubMed/MedlinePlus Connect) servent à retrouver des ressources documentaires. Elles ne remplacent pas les manuels, notices fabricants, recommandations EUCAST/CLSI, ICSH, ni la validation par le biologiste responsable.
