# TP1 : staging et ingestion de l'API Vélib' Métropole

> Projet d'ingestion de données développé avec **Python** et **Oracle** : récupération de l'état des stations Vélib' via une API ouverte, puis stockage brut, dédoublonné et historisé dans une table de staging.

---

## Description

Ce TP met en place la première brique d'un pipeline de données : appeler une API, stocker les réponses **telles quelles** dans une table de staging, sans perte ni doublon, et pouvoir relancer le script à tout moment sans corrompre les données (**idempotence**).

---

## Auteure

- **Nom** : REHANE Souhila
- **Cours** : M1, ingestion de données

---

## Fonctionnalités

- **Appel de l'API** : récupération de l'état de toutes les stations Vélib'
- **Stockage brut** : chaque station est conservée au format JSON, telle que renvoyée par l'API
- **Déduplication** : un contenu identique n'est jamais inséré deux fois
- **Historisation** : si l'état d'une station change, une nouvelle ligne est ajoutée
- **Traçabilité** : chaque exécution a un identifiant (`run_id`) et chaque ligne une date d'arrivée

---

## Source

| Élément | Valeur |
|---|---|
| **API** | Vélib' Métropole (open data) |
| **URL** | https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json |
| **Liste des objets** | `data.stations` |
| **Identifiant d'un objet** | `station_id` |
| **Authentification** | Aucune clé, aucun secret dans le dépôt |

---

## Base de données

Une seule table de staging, `velib_raw`, créée par `tp1-rehane/sql/001_init_staging.sql`.

| Colonne | Type | Rôle |
|---|---|---|
| `id` | `NUMBER` (identité) | Identifiant technique de la ligne |
| `source` | `VARCHAR2(100)` | Nom de l'API |
| `endpoint` | `VARCHAR2(500)` | URL appelée, sans clé ni secret |
| `external_id` | `VARCHAR2(200)` | Identifiant de la station dans l'API |
| `ingested_at` | `TIMESTAMP WITH TIME ZONE` | Date d'arrivée chez nous, remplie par la base |
| `run_id` | `VARCHAR2(100)` | Identifiant de l'exécution du script |
| `payload` | `JSON` | Objet tel que renvoyé par l'API |
| `payload_hash` | `VARCHAR2(64)` | SHA-256 du payload, pour détecter les doublons |

- **Clé primaire** : `id`
- **Contrainte d'unicité** : `uq_velib_raw UNIQUE (source, external_id, payload_hash)`
- **Contraintes** : `NOT NULL` sur toutes les colonnes

---

## Déduplication et historisation

Le hash SHA-256 du `payload` est calculé avant l'insertion. La contrainte d'unicité `(source, external_id, payload_hash)` fait le reste :

- **même station, même contenu** : la ligne est ignorée (compteur « doublons »)
- **même station, contenu modifié** : une nouvelle ligne est insérée (historique de l'état de la station)

Relancer le script ne crée donc jamais de doublon : il n'ajoute que ce qui a changé. L'insertion se termine par un **commit unique** en fin de `store()`, ce qui évite un état à moitié écrit en cas d'incident.

---

## Configuration

Aucun mot de passe n'est écrit dans le code. Les accès viennent de variables d'environnement, ou d'un fichier `.env` **non versionné** (déclaré dans `.gitignore`).

| Variable | Exemple |
|---|---|
| `DB_USER` | `staging` |
| `DB_PASSWORD` | *(votre mot de passe)* |
| `DB_DSN` | `localhost:1521/FREEPDB1` |

---

## Lancer le projet

1. Installer les dépendances :

```bash
pip install -r requirements.txt
```

2. Appliquer le squelette : exécuter `tp1-rehane/sql/001_init_staging.sql` depuis la connexion `staging`.

3. Lancer l'ingestion :

```bash
python tp1-rehane/ingest_velib.py
```

---

## Résultats

### 1. Frontières entre schémas

La table appartient au schéma `staging`. Le même comptage, lancé depuis trois connexions, avant la première ingestion :

| Connexion | Requête | Résultat |
|---|---|---|
| `oracle-free-staging` | `SELECT count(*) FROM velib_raw;` | 0 |
| `oracle-free-admin` | `SELECT count(*) FROM staging.velib_raw;` | 0 |
| `oracle-free-integration` | `SELECT count(*) FROM staging.velib_raw;` | `ORA-00942 : table or view "STAGING"."VELIB_RAW" does not exist` |

**Interprétation.** Le propriétaire (`staging`) et l'administrateur voient la table. La connexion `integration` n'a aucun droit dessus : Oracle répond comme si la table n'existait pas, ce qui masque même son existence. C'est la frontière voulue entre les schémas.

### 2. Trois lancements successifs

| Lancement | `run_id` | Insérées | Doublons |
|---:|---|---:|---:|
| 1 | `20261206T170613-1a88e408` | 1 525 | 0 |
| 2 | `20261206T170616-307dcad7` | 0 | 1 525 |
| 3 | `20261206T170622-4c8b7982` | 67 | 1 458 |

**Interprétation.** Le premier lancement remplit la table. Le deuxième, quelques secondes plus tard, ne trouve que des doublons. Au troisième, Vélib' a mis à jour le nombre de vélos de certaines stations : le payload change, donc son hash aussi, et la ligne est une **nouvelle version**, ce qui est voulu en staging.

### 3. Lignes par exécution (`GROUP BY run_id`)

| `run_id` | Lignes | Début |
|---|---:|---|
| `20261206T170613-1a88e408` | 1 525 | 06-DEC-26 17:06:14 |
| `20261206T170622-4c8b7982` | 67 | 06-DEC-26 17:06:22 |

Le deuxième lancement (0 insertion) n'apparaît pas : il n'a écrit aucune ligne.

### 4. Extraction d'un champ JSON

Lecture du nombre de vélos directement dans la colonne `payload` (10 premières lignes) :

| `external_id` | Vélos | `ingested_at` |
|---|---:|---|
| 213688169 | 3 | 06-DEC-26 17:06:14.543059 |
| 19179944124 | 12 | 06-DEC-26 17:06:14.553625 |
| 18795078746 | 5 | 06-DEC-26 17:06:14.557237 |
| 36255 | 0 | 06-DEC-26 17:06:14.558393 |
| 251039991 | 8 | 06-DEC-26 17:06:14.559411 |
| 85002689 | 22 | 06-DEC-26 17:06:14.560183 |
| 2515829865 | 6 | 06-DEC-26 17:06:14.560913 |
| 516709288 | 2 | 06-DEC-26 17:06:14.561635 |
| 37874517 | 18 | 06-DEC-26 17:06:14.562097 |
| 210565680 | 12 | 06-DEC-26 17:06:14.562701 |

### 5. Contrôle de complétude

1 525 + 67 = **1 592 lignes**, et aucun `external_id` vide :

| Total | Avec identifiant |
|---:|---:|
| 1 592 | 1 592 |

---

## Panne volontaire (partie 3.2)

Erreur obtenue en remplaçant l'URL par une fausse adresse :

```
  File "tp1-rehane\ingest_velib.py", line 45, in <module>
    inserees, doublons = store(fetch(), run_id)
                               ^^^^^^^
  File "tp1-rehane\ingest_velib.py", line 15, in fetch
    resp.raise_for_status()
requests.exceptions.HTTPError: 403 Client Error: Forbidden for url:
https://velib-metropole-opendata.smovengo.cloud/faux.json
```

| Question | Réponse |
|---|---|
| Le script a-t-il planté ? | Oui. `raise_for_status()` lève une exception dans `fetch()`, avant toute connexion à la base. |
| Que contient la base pour ce `run_id` ? | Rien : `fetch()` échoue avant `store()`, aucune ligne n'est insérée. |
| Que ferais-je demain matin ? | Lire l'erreur, vérifier l'URL, le réseau et la disponibilité de l'API, puis relancer. La relance est sans risque grâce à la contrainte `UNIQUE` et au commit unique en fin de `store()`. |

**Relance avec la bonne URL** : `run 20261206T170837-e618149f : 288 inserées, 1237 doublons`

| Après la relance | Lignes |
|---|---:|
| `SELECT COUNT(*) FROM velib_raw` | **1 880** |

Vérification : 1 525 + 67 + 288 = 1 880.

---

## Sécurité

- Aucun mot de passe en clair : variables d'environnement ou `.env`
- `.env` et `env.ps1` sont ignorés par Git
- Le mot de passe en dur de `ingest_meteo.py` a été retiré et remplacé par les mêmes variables

---

## Technologies utilisées

| Outil | Usage |
|---|---|
| **Python 3.12** | Script d'ingestion |
| **requests** | Appel de l'API |
| **oracledb** | Connexion et insertion dans Oracle |
| **python-dotenv** | Lecture du fichier `.env` |
| **Oracle (FREEPDB1)** | Base de données de staging |
| **Git / GitHub** | Versionnement, branche `tp-1` et pull request |

---

## Limites

- L'ancien mot de passe de `ingest_meteo.py` reste visible dans l'historique Git (compte local de TP)
- Le script n'est pas planifié : il se lance à la main
- Le payload est stocké brut, sans transformation : l'exploitation viendra dans une couche suivante

---

## Structure du dépôt

```
m1-ingestion-1/
├── ingest_meteo.py          # ingestion météo (TP précédent)
├── requirements.txt
├── sql/
│   ├── 000_create_schemas.sql
│   └── 001_init_staging.sql
└── tp1-rehane/
    ├── ingest_velib.py
    └── sql/
        └── 001_init_staging.sql
```
