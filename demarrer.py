"""Prépare votre atelier : copie le kit dans atelier/, tire votre fiche de mission et vos données.

Appelé par installer.sh. Pour le relancer à la main :
    python demarrer.py --kit <dossier du kit> --dest <votre dépôt>/atelier --identifiant nom.prenom
Vos fichiers déjà modifiés ne sont jamais écrasés.
"""
import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

from mission import TYPES_LOINC, mission, normaliser

A_COPIER = ["SUJET.md", "commun.py", "a_fhir.py", "c_recherche.py", "d_cohorte.py", "dags/atelier_cr.py",
            "docker-compose.yml", "requirements.txt", "requirements-airflow.txt", "airflow_env.sh",
            "airflow_lancer.sh", "airflow_verifier.sh", "reprise/charger_reprise.py"]
JOURS_FR = {"2026-11-30": "lundi 30 novembre", "2026-12-01": "mardi 1er décembre", "2026-12-02": "mercredi 2 décembre",
            "2026-12-03": "jeudi 3 décembre", "2026-12-04": "vendredi 4 décembre", "2026-12-05": "samedi 5 décembre"}


def identifiant_du_depot(dest: Path) -> str:
    """« dupont.elodie.optiondata.2026 » → « dupont.elodie »"""
    nom = dest.resolve().parent.name.lower()
    for marque in (".optiondata", ".option_data", ".option-data", ".option"):
        if marque in nom:
            return nom.split(marque)[0]
    return nom


def fiche(m: dict, a_expliquer: list) -> str:
    h, mn = str(int(m["dag_heure"][:2])), m["dag_heure"][3:]
    if m["dag_convention"] == "jour":
        regle = (f"Votre DAG tourne **tous les jours à {h} h {mn}** (heure de Paris) et traite **l'export du jour même** : "
                 f"l'exécution du 30 novembre à {h} h {mn} traite l'export du 30 novembre.")
    else:
        regle = (f"Votre DAG tourne **tous les jours à {h} h {mn}** (heure de Paris) et traite **l'export de la veille** : "
                 f"l'exécution du 1er décembre à {h} h {mn} traite l'export du 30 novembre.")
    formes = ", ".join(f"« {f} »" for f in m["formes"])
    return f"""# Fiche de mission · {m['identifiant']}

Cette fiche est la vôtre : les paramètres changent d'un étudiant à l'autre, et vos données aussi (lot {m['lot']:02d}).
Un code recopié chez un voisin donnera donc des réponses fausses. Le sujet commun est dans [SUJET.md](SUJET.md).

## Votre pathologie

| | |
|---|---|
| Pathologie | **{m['nom']}** (code court `{m['pathologie']}`) |
| Abréviation | {m['abreviation']} |
| Formes à reconnaître dans les textes | {formes} |
| Diagnostics codés (CIM-10) | codes commençant par {' ou '.join(m['cim10'])} |

## Partie A · vos deux chiffres (A7)

- Nombre de comptes rendus en vigueur de type LOINC **{m['type_loinc']}** ({TYPES_LOINC[m['type_loinc']]}).
- Âge moyen des comptes rendus en vigueur du service **{m['service_requete']}**.

## Partie B · votre DAG

- {regle}
- Il doit traiter exactement les cinq exports, du 30 novembre au 4 décembre 2026, puis s'arrêter.
- En cas d'échec d'une tâche : **{m['dag_retries']} nouvelles tentatives**, espacées de **{m['dag_delai_retry_s']} secondes**.
- Porte qualité : le flux s'arrête si plus de **{round(m['seuil_rejets'] * 100)} %** des lignes d'un export sont rejetées.
- Une fois les cinq jours passés, rejouez l'exécution qui traite l'export du **{JOURS_FR[m['jour_a_rejouer']]}**.

## Partie C · votre index et vos requêtes

- Nom de votre index : `{m['index_fr']}`
- Ligne de synonymes : `{', '.join(f.lower() for f in m['formes'])}`
- Requête Q3 : service **{m['service_requete']}**, comptes rendus datés du **{m['date_seuil']}** ou après.
- Phrase à analyser : « {m['phrase_analyse']} »

## Vos questions rédigées

Elles sont dans `rendu/REPONSES.md`. Elles portent sur vos données : patient {m['patient_requete']}, documents
{a_expliquer[0]} et {a_expliquer[1]}.
"""


def questions(m: dict, a_expliquer: list) -> str:
    h, mn = str(int(m["dag_heure"][:2])), m["dag_heure"][3:]
    return f"""# Réponses rédigées · {m['identifiant']}

Répondez sous chaque question, en quelques lignes. Ne modifiez pas les titres.

## A-1 · Recherche FHIR

Écrivez la requête de recherche FHIR (la ligne `GET ...`) qui renverrait, sur un serveur FHIR R4, les
DocumentReference du patient **{m['patient_requete']}**, de type LOINC **{m['type_loinc']}**
({TYPES_LOINC[m['type_loinc']]}), datés du **{m['date_seuil']}** ou après, du plus récent au plus ancien,
par pages de 20.

Réponse :

## A-2 · Deux documents de vos exports

Que deviennent les documents **{a_expliquer[0]}** et **{a_expliquer[1]}** dans votre traitement, et pourquoi ?
Citez pour chacun la règle du sujet (R1 à R6) et ce que vous avez observé dans la ressource.

Réponse :

## B-1 · Prévoir les exécutions

Votre DAG vient d'être créé, il est en pause. Vous l'activez le **{JOURS_FR[m['jour_activation']]} 2026 à 10 h 00**
(heure de Paris). Quelles exécutions le scheduler lance-t-il aussitôt ? Donnez leur `logical_date` et le jour d'export
que chacune traite. Quand aura lieu l'exécution suivante ?

Réponse :

## B-2 · Rejouer un jour

Vous avez rejoué l'export du **{JOURS_FR[m['jour_a_rejouer']]}** après les cinq jours. Qu'est-ce qui aurait pu changer
dans l'index, et comment votre tâche `indexer` l'évite-t-elle ? Pourquoi les exécutions ne doivent-elles pas tourner
en parallèle ?

Réponse :

## C-1 · Lire les résultats

(a) Votre analyseur `fr_medical` transforme « {m['phrase_analyse']} » en une liste de termes (clé `analyse` de
`rendu/reponses.json`). Expliquez ce qui est arrivé à chaque mot, filtre par filtre.
(b) Expliquez l'écart entre `q4_brut` et `q4_fr`, puis pourquoi `q1` est plus grand que `q2`.

Réponse :

## D-1 · Regard critique

(a) Donnez l'identifiant d'un compte rendu de votre corpus que la recherche par mot-clé compte à tort, et recopiez la
phrase en cause. (b) Donnez-en un que EDS-NLP classe mal, si vous en trouvez un, et dites pourquoi.
(c) En cinq lignes : que vérifieriez-vous avant d'utiliser cette cohorte dans une étude, et quelles précautions
imposeraient des données de santé réelles ?

Réponse :
"""


def preparer(kit: Path, dest: Path, identifiant: str = None, forcer: bool = False):
    ident = normaliser(identifiant or identifiant_du_depot(dest))
    if ident.count(".") < 1:
        raise SystemExit(f"Identifiant « {ident} » inattendu : donnez-le sous la forme nom.prenom "
                         "(bash installer.sh nom.prenom).")
    m = mission(ident)
    dest.mkdir(parents=True, exist_ok=True)
    deja = dest / "rendu" / "identite.json"
    if deja.exists() and json.loads(deja.read_text())["identifiant"] != ident and not forcer:
        raise SystemExit(f"Ce dossier est déjà préparé pour {json.loads(deja.read_text())['identifiant']}. "
                         "Supprimez atelier/ pour repartir de zéro.")
    for nom in A_COPIER:
        cible = dest / nom
        if cible.exists() and nom.endswith(".py") and nom != "commun.py" and not nom.startswith("reprise"):
            print(f"  conservé (déjà présent) : {nom}")
            continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(kit / nom, cible)
    shutil.copy(kit / "gitignore", dest / ".gitignore")
    # Données : le lot de l'étudiant, et le lot de reprise commun
    lot = kit / "lots" / f"lot{m['lot']:02d}"
    if (dest / "donnees").exists():
        shutil.rmtree(dest / "donnees")
    shutil.copytree(lot / "export", dest / "donnees" / "export")
    shutil.copytree(lot / "referentiel", dest / "donnees" / "referentiel")
    shutil.copy(lot / f"annotations_{m['pathologie']}.csv", dest / "donnees" / "annotations.csv")
    for sous in ("jours", "referentiel"):
        if (dest / "reprise" / sous).exists():
            shutil.rmtree(dest / "reprise" / sous)
        shutil.copytree(kit / "reprise" / sous, dest / "reprise" / sous)
    shutil.copy(kit / "reprise" / f"annotations_{m['pathologie']}.csv", dest / "reprise" / f"annotations_{m['pathologie']}.csv")
    tous = json.loads((lot / "a_expliquer.json").read_text())
    a_expliquer = [tous[i] for i in m["rang_a_expliquer"]]
    (dest / "MISSION.md").write_text(fiche(m, a_expliquer), encoding="utf-8")
    (dest / "rendu").mkdir(exist_ok=True)
    if not (dest / "rendu" / "REPONSES.md").exists():
        (dest / "rendu" / "REPONSES.md").write_text(questions(m, a_expliquer), encoding="utf-8")
    deja.write_text(json.dumps({"identifiant": ident, "prepare_le": datetime.now().isoformat(timespec="seconds")}) + "\n")
    print(f"Atelier préparé pour {ident} dans {dest}")
    print("Lisez d'abord MISSION.md (votre fiche), puis SUJET.md.")
    return m


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kit", default=Path(__file__).resolve().parent, type=Path)
    p.add_argument("--dest", required=True, type=Path)
    p.add_argument("--identifiant")
    p.add_argument("--forcer", action="store_true")
    a = p.parse_args()
    preparer(a.kit, a.dest, a.identifiant, a.forcer)
