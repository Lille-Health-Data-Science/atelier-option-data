#!/usr/bin/env bash
# Installe l'atelier dans VOTRE dépôt de rendu (dossier atelier/).
# À lancer depuis la racine de votre dépôt de rendu, après avoir cloné le kit :
#     git clone --depth 1 https://github.com/Lille-Health-Data-Science/atelier-option-data.git /tmp/kit
#     bash /tmp/kit/installer.sh              (ou : bash /tmp/kit/installer.sh nom.prenom)
# Relançable sans risque : vos fichiers déjà modifiés ne sont pas écrasés.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
DEPOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
# Python 3.10 à 3.13, avec venv. Les Codespaces récents ont Python 3.14 par défaut, mais aussi un 3.13
# dans /usr/local/python : on prend le premier Python pris en charge.
python_ok() {
  "$1" -c 'import sys, venv, ensurepip; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)' >/dev/null 2>&1
}
PY=""
for c in ${PYTHON:-} python3 python3.12 python3.13 python3.11 python3.10 \
         /usr/local/python/3.12*/bin/python3 /usr/local/python/3.13*/bin/python3 \
         /usr/local/python/3.11*/bin/python3 /usr/local/python/3.10*/bin/python3; do
  { command -v "$c" >/dev/null 2>&1 || [ -x "$c" ]; } || continue
  if python_ok "$c"; then PY="$(command -v "$c" 2>/dev/null || echo "$c")"; break; fi
done
if [ -z "$PY" ]; then
  echo "Aucun Python 3.10 à 3.13 utilisable (avec venv) n'a été trouvé. Utilisez un Codespace,"
  echo "ou indiquez-en un : PYTHON=/chemin/vers/python3.12 bash $KIT/installer.sh"
  exit 1
fi
VER="$("$PY" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "Python $VER : $PY"

echo "== 1/4 · Votre fiche de mission et vos données"
if [ -n "${1:-}" ]; then
  "$PY" "$KIT/demarrer.py" --kit "$KIT" --dest "$DEPOT/atelier" --identifiant "$1"
else
  "$PY" "$KIT/demarrer.py" --kit "$KIT" --dest "$DEPOT/atelier"
fi
cd "$DEPOT/atelier"

echo "== 2/4 · OpenSearch (téléchargement de l'image en arrière-plan)"
if command -v docker >/dev/null 2>&1; then
  (docker compose up -d > .installation_opensearch.log 2>&1 || echo "ECHEC docker compose : voir atelier/.installation_opensearch.log") &
else
  echo "Docker est absent : installez Docker Desktop, ou travaillez dans un Codespace."
fi

echo "== 3/4 · Deux environnements Python (3 à 6 minutes) : .venv (scripts) et .venv-airflow (Airflow 3.3.2)"
(
  [ -x .venv/bin/python ] || "$PY" -m venv .venv
  .venv/bin/python -m pip install --quiet --upgrade pip
  .venv/bin/python -m pip install --quiet -r requirements.txt
) > .installation_venv.log 2>&1 &
P1=$!
(
  [ -x .venv-airflow/bin/python ] || "$PY" -m venv .venv-airflow
  .venv-airflow/bin/python -m pip install --quiet --upgrade pip
  .venv-airflow/bin/python -m pip install --quiet "apache-airflow==3.3.2" -r requirements-airflow.txt \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.3.2/constraints-${VER}.txt"
) > .installation_airflow.log 2>&1 &
P2=$!
wait $P1 || { echo "ECHEC de l'installation de .venv : voir atelier/.installation_venv.log"; }
wait $P2 || { echo "ECHEC de l'installation de .venv-airflow : voir atelier/.installation_airflow.log"; }
wait

echo "== 4/4 · Vérifications"
.venv/bin/python -c "import edsnlp, opensearchpy, pandas; print('  .venv : EDS-NLP', edsnlp.__version__, 'prêt')" || true
.venv-airflow/bin/airflow version 2>/dev/null | sed 's/^/  .venv-airflow : Airflow /' || echo "  Airflow : installation à vérifier"
(source airflow_env.sh && airflow db migrate > .installation_airflow_db.log 2>&1) || echo "  Base d'Airflow : voir atelier/.installation_airflow_db.log"
for i in $(seq 1 30); do
  if curl -fs localhost:9200 >/dev/null 2>&1; then echo "  OpenSearch répond sur localhost:9200"; break; fi
  sleep 4
done
curl -fs localhost:9200 >/dev/null 2>&1 || echo "  OpenSearch ne répond pas encore : attendez une minute, puis « curl localhost:9200 »"
grep -q "installation_" .gitignore 2>/dev/null || echo ".installation_*.log" >> .gitignore

cat <<FIN

Installation terminée. Pour travailler :
    cd atelier
    source .venv/bin/activate          (dans chaque nouveau terminal)
    python a_fhir.py                   (partie A)
Dans un SECOND terminal, pour la partie B :
    cd atelier && bash airflow_lancer.sh
Commencez par lire atelier/MISSION.md, puis atelier/SUJET.md.
FIN
