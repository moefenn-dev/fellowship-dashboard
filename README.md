# Fellowship Dashboard

**English** | [Français](#version-française)

A SQL database built from fellowship nomination forms, to prepare Power BI dashboards such as the candidates' countries of origin.

> **Status: in progress.** The database and its queries are ready. The dashboards are not built yet.

## Background

This project follows [fellowship-pipeline](https://github.com/moefenn-dev/fellowship-pipeline), which turns PDF nomination forms into an Excel workbook. This one loads that workbook into a database, where the data is easier to query. It is a personal project, not an official United Nations tool.

**All the candidates are fictional.** The workbook in [`data`](data) comes from 1,000 invented forms, so the figures say nothing about real applicants.

## Quick start

```
pip install -r requirements.txt
python load.py          # creates fellowships.db
python -m pytest        # runs the tests
```

## Database

SQLite is included with Python, so there is no server to install, and the database is a single file. [`schema.sql`](schema.sql) defines the tables, and [`load.py`](load.py) fills them.

| Table | One row per |
|---|---|
| `candidates` | candidate |
| `languages` | language spoken by a candidate |
| `education` | degree |
| `residence_abroad` | stay abroad |
| `employment` | post |
| `issues` | answer to check by hand |

`candidate_id` links the tables. The database refuses a language, degree, stay or post whose candidate does not exist.

## Queries

[`views.sql`](views.sql) holds the queries for the dashboards, saved in the database as views.

| View | Content |
|---|---|
| `candidate_profile` | One row per candidate: country of birth, age, highest degree, field, number of languages |
| `candidates_by_country` | Candidates per country of birth |
| `candidates_by_degree` | Candidates per highest degree |
| `candidates_by_field` | Candidates per preferred field of study |
| `candidates_by_language` | Candidates per language, and how many speak it at the "Excellent" level |

```
python show.py                          # lists the views
python show.py candidates_by_country    # shows one of them
```

---

## Version française

Une base de données SQL construite à partir de formulaires de candidature à des bourses, pour préparer des tableaux de bord Power BI, par exemple sur les pays d'origine des candidats.

> **Statut : en cours.** La base de données et ses requêtes sont prêtes. Les tableaux de bord ne sont pas encore créés.

### Contexte

Ce projet est la suite de [fellowship-pipeline](https://github.com/moefenn-dev/fellowship-pipeline), qui transforme des formulaires PDF en classeur Excel. Celui-ci charge ce classeur dans une base de données, où les données sont plus faciles à interroger. C'est un projet personnel, et non un outil officiel des Nations Unies.

**Tous les candidats sont fictifs.** Le classeur du dossier [`data`](data) provient de 1 000 formulaires inventés : les chiffres ne disent donc rien sur de vrais candidats.

### Démarrage rapide

```
pip install -r requirements.txt
python load.py          # crée fellowships.db
python -m pytest        # lance les tests
```

### Base de données

SQLite est inclus avec Python : il n'y a pas de serveur à installer, et la base tient dans un seul fichier. [`schema.sql`](schema.sql) définit les tables, et [`load.py`](load.py) les remplit.

| Table | Une ligne par |
|---|---|
| `candidates` | candidat |
| `languages` | langue parlée par un candidat |
| `education` | diplôme |
| `residence_abroad` | séjour à l'étranger |
| `employment` | emploi |
| `issues` | réponse à vérifier à la main |

`candidate_id` relie les tables. La base refuse une langue, un diplôme, un séjour ou un emploi dont le candidat n'existe pas.

### Requêtes

[`views.sql`](views.sql) contient les requêtes des tableaux de bord, enregistrées dans la base sous forme de vues.

| Vue | Contenu |
|---|---|
| `candidate_profile` | Une ligne par candidat : pays de naissance, âge, diplôme le plus élevé, domaine, nombre de langues |
| `candidates_by_country` | Candidats par pays de naissance |
| `candidates_by_degree` | Candidats par diplôme le plus élevé |
| `candidates_by_field` | Candidats par domaine d'études souhaité |
| `candidates_by_language` | Candidats par langue, et combien la parlent au niveau « Excellent » |

```
python show.py                          # liste les vues
python show.py candidates_by_country    # affiche l'une d'elles
```
