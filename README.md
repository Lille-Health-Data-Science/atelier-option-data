# Atelier évalué · option Data · M2 Data Science en santé

Séance 4 (Université de Lille) : lancé le samedi 12 décembre 2026, **à rendre au plus tard le samedi 16 janvier 2027
à 18 h** (heure de Paris). Atelier individuel, noté, qui assemble les trois séances : FHIR, Airflow, OpenSearch
(et EDS-NLP).

Ce dépôt est le **kit** : vous ne travaillez pas dedans. Vous l'installez dans **votre dépôt de rendu**
(`<nom>.<prenom>.optiondata.2026`), où il crée un dossier `atelier/` avec votre fiche de mission et vos données.

> Toutes les données sont **fictives** : aucun patient réel. La sécurité d'OpenSearch est désactivée pour l'atelier :
> jamais de données réelles dans cette installation.

## Installer (à 9 h, pendant la présentation du sujet)

Le plus simple, sur tous les ordinateurs : un **Codespace sur votre dépôt de rendu**
(*Code › Codespaces › Create codespace on main*). Si l'éditeur demande « Faites-vous confiance aux auteurs des
fichiers de ce dossier ? », cliquez sur « Approuver le dossier et continuer ».

Dans le terminal du Codespace (ou de votre ordinateur, depuis la racine de votre dépôt de rendu) :

```bash
git clone --depth 1 https://github.com/Lille-Health-Data-Science/atelier-option-data.git /tmp/kit
bash /tmp/kit/installer.sh
```

L'installation dure 4 à 6 minutes : votre fiche de mission, vos données, OpenSearch 3.8.0 (Docker), et deux
environnements Python (`.venv` pour les scripts, `.venv-airflow` pour Airflow 3.3.2).

Si le script ne reconnaît pas votre nom d'après celui du dépôt : `bash /tmp/kit/installer.sh nom.prenom`.

Sur votre ordinateur plutôt que dans un Codespace, il faut Docker Desktop, Python 3.10 à 3.13 et macOS ou Linux
(Windows : WSL2, ou un Codespace).

## Travailler

```bash
cd atelier
source .venv/bin/activate        # dans chaque nouveau terminal
```

1. Lisez `MISSION.md` : c'est **votre** fiche, différente de celle des autres.
2. Lisez `SUJET.md` et suivez les parties A à D.
3. Pour la partie B, lancez Airflow dans un second terminal : `bash airflow_lancer.sh` (onglet **Ports**, ligne 8080).

## Rendre

À la fin de chaque partie, depuis la racine de votre dépôt :

```bash
git add atelier && git commit -m "Partie A" && git push
```

Dernier `git push` avant le **samedi 16 janvier 2027 à 18 h** (heure de Paris). Ce qui est noté : `atelier/rendu/`
et votre code.

## Contenu du kit

| Élément | Rôle |
|---|---|
| `installer.sh`, `demarrer.py`, `mission.py` | Installation, fiche de mission et données de chaque étudiant |
| `SUJET.md` | Le sujet commun |
| `a_fhir.py`, `dags/atelier_cr.py`, `c_recherche.py`, `d_cohorte.py` | Les quatre fichiers à compléter |
| `commun.py` | Outils fournis (chemins, client OpenSearch, enregistrement des réponses) |
| `lots/` | Les lots de données (un par étudiant, tiré d'après son nom) |
| `reprise/` | Fichiers de reprise, pour continuer si une partie bloque |
| `docker-compose.yml`, `requirements*.txt`, `airflow_*.sh` | Installation d'OpenSearch et d'Airflow |
