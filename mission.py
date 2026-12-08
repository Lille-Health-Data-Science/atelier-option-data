"""Fiche de mission de l'atelier : chaque étudiant a la sienne, calculée à partir de son identifiant.

Ce module ne contient aucune réponse : seulement les paramètres de l'énoncé.
"""
import hashlib
import unicodedata

JOURS = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
N_LOTS = 24                     # lots de données distribués (le lot 0 sert de reprise)

PATHOLOGIES = {
    "ic":   {"nom": "insuffisance cardiaque", "abreviation": "IC",
             "formes": ["insuffisance cardiaque", "IC", "défaillance cardiaque"], "cim10": ["I50"]},
    "hta":  {"nom": "hypertension artérielle", "abreviation": "HTA",
             "formes": ["hypertension artérielle", "HTA", "hypertension"], "cim10": ["I10"]},
    "avc":  {"nom": "accident vasculaire cérébral", "abreviation": "AVC",
             "formes": ["accident vasculaire cérébral", "AVC", "infarctus cérébral"], "cim10": ["I63", "I64"]},
    "irc":  {"nom": "insuffisance rénale chronique", "abreviation": "IRC",
             "formes": ["insuffisance rénale chronique", "IRC", "maladie rénale chronique"], "cim10": ["N18"]},
    "bpco": {"nom": "bronchopneumopathie chronique obstructive", "abreviation": "BPCO",
             "formes": ["bronchopneumopathie chronique obstructive", "BPCO", "bronchite chronique obstructive"],
             "cim10": ["J44"]},
    "fa":   {"nom": "fibrillation atriale", "abreviation": "FA",
             "formes": ["fibrillation atriale", "FA", "fibrillation auriculaire"], "cim10": ["I48"]},
}
CIBLES = list(PATHOLOGIES)
SERVICES_REQUETE = {            # services proposés pour la requête filtrée, par pathologie
    "ic": ["Cardiologie", "Urgences", "Gériatrie"],
    "hta": ["Cardiologie", "Néphrologie", "Médecine interne"],
    "avc": ["Neurologie", "Urgences", "Gériatrie"],
    "irc": ["Néphrologie", "Gériatrie", "Médecine interne"],
    "bpco": ["Pneumologie", "Urgences", "Cardiologie"],
    "fa": ["Cardiologie", "Neurologie", "Urgences"],
}
DATES_SEUIL = ["2026-12-01", "2026-12-02", "2026-12-03"]
HORAIRES = [("06:15", "veille"), ("07:30", "veille"), ("05:45", "veille"),
            ("21:45", "jour"), ("22:30", "jour"), ("23:15", "jour")]
TYPES_LOINC = {"18842-5": "Lettre de sortie", "11488-4": "Compte rendu de consultation",
               "34111-5": "Compte rendu de passage aux urgences", "11506-3": "Compte rendu d'hospitalisation"}
PHRASES_ANALYSE = [
    "L'insuffisance rénale chronique s'est aggravée",
    "Pas d'antécédents d'hypertension artérielle connus",
    "Les fibrillations atriales paroxystiques récidivantes",
    "Une décompensation cardiaque aiguë traitée aux urgences",
    "Des accidents vasculaires cérébraux ischémiques anciens",
    "L'exacerbation de la bronchopneumopathie a été traitée",
]


def normaliser(identifiant: str) -> str:
    """« Dupont.Élodie » → « dupont.elodie » : minuscules, sans accents, sans espaces."""
    s = unicodedata.normalize("NFKD", identifiant.strip().lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "".join(c for c in s if c.isalnum() or c in ".-")


def mission(identifiant: str) -> dict:
    """Paramètres de l'énoncé pour un identifiant « nom.prenom »."""
    ident = normaliser(identifiant)
    h = int(hashlib.sha256(("atelier-s4-2026:" + ident).encode()).hexdigest(), 16)

    def tirer(liste):
        nonlocal h
        h, r = divmod(h, len(liste))
        return liste[r]

    lot = tirer(list(range(1, N_LOTS + 1)))
    patho = tirer(CIBLES)
    heure, convention = tirer(HORAIRES)
    m = {
        "identifiant": ident,
        "lot": lot,
        "pathologie": patho,
        **PATHOLOGIES[patho],
        "service_requete": tirer(SERVICES_REQUETE[patho]),
        "date_seuil": tirer(DATES_SEUIL),
        "dag_heure": heure,
        "dag_convention": convention,          # « jour » : le DAG traite l'export du jour ; « veille » : celui de la veille
        "dag_retries": tirer([2, 3, 4]),
        "dag_delai_retry_s": tirer([10, 20, 30]),
        "seuil_rejets": tirer([0.20, 0.25, 0.30]),
        "jour_a_rejouer": tirer(JOURS[1:4]),
        "type_loinc": tirer(list(TYPES_LOINC)),
        "patient_requete": f"P{tirer(list(range(1, 200))):04d}",
        "phrase_analyse": tirer(PHRASES_ANALYSE),
        "rang_a_expliquer": [tirer([0, 1, 2]), tirer([3, 4, 5])],
        "jour_activation": tirer(["2026-12-02", "2026-12-03"]),
    }
    m["index_brut"] = "cr_brut"
    m["index_fr"] = f"cr_{patho}"
    return m


if __name__ == "__main__":
    import json, sys
    print(json.dumps(mission(sys.argv[1]), ensure_ascii=False, indent=2))
