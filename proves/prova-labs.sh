#!/bin/bash
# prova-labs.sh — demos i laboratoris amb Docker, com els farà l'alumnat. Esborra els seus contenidors en acabar.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../exemples"
titol() { printf '\n########## %s\n' "$*"; }
neteja() {
  docker compose down -v
  (cd lab4-porpra && docker compose down -v --rmi local)
  (cd lab3-rescat && docker compose --profile rescat down -v)
  (cd replicacio && docker compose down -v)
}
trap neteja EXIT

titol 'Motors i demos'
./prepara.sh
python3 demos/demo.py --prova

titol 'Lab 1 · auditors'
docker compose exec -T postgres psql -X -v ON_ERROR_STOP=1 -U postgres empresa <lab1-auditor/auditor-postgres.sql
docker compose exec -T mariadb sh -c 'mariadb -t -uroot -p"$(cat /run/secrets/clau_admin)"' <lab1-auditor/auditor-mariadb.sql

titol 'Lab 4 · porpra'
(
  cd lab4-porpra
  docker compose up -d --build --wait bd
  docker compose up -d vulnerable segur
  docker compose run --rm -T -e CLAU_NOVA=una-clau-ben-llarga segur python alta.py anna.puig
  sleep 2
  python3 ataca.py 8081 && exit 1 || [[ $? == 7 ]]        # tots set han de funcionar contra la insegura
  python3 ataca.py 8082                                   # i cap contra la segura
  curl -fsS 'http://127.0.0.1:8082/entra?usuari=anna.puig&clau=una-clau-ben-llarga' | grep -q 'Hola, anna.puig'
)

titol 'Lab 3 · rescat'
lab3-rescat/simulacre.sh

titol 'Replicació en cadena'
replicacio/prova.sh
