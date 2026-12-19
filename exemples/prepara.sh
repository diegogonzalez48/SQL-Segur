#!/bin/bash
# prepara.sh — crea la clau d'administrador, engega els dos motors i hi carrega la base «empresa».
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -s clau_admin.txt ]]; then
  # 644: el contenidor la llegeix amb un altre usuari. La carpeta, en canvi, només és teva.
  head -c 256 /dev/urandom | base64 -w0 | tr -dc 'A-Za-z0-9' | cut -c1-24 >clau_admin.txt
  echo "Clau nova a exemples/clau_admin.txt (no es puja mai a Git)"
fi
docker compose up -d --wait
python3 demos/demo.py --carrega
echo "Entra-hi amb:"
echo "  docker compose exec postgres psql -U postgres empresa"
echo "  docker compose exec mariadb sh -c 'mariadb -uroot -p\"\$(cat /run/secrets/clau_admin)\" empresa'"
