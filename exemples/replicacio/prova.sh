#!/bin/bash
# prova.sh — engega la cadena i comprova què passa quan cau cada node.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
[[ -s clau_replica.txt ]] || { head -c 256 /dev/urandom | base64 -w0 | tr -dc 'A-Za-z0-9' | cut -c1-24 >clau_replica.txt; }
sql()    { docker compose exec -T "$1" psql -X -U postgres -d empresa -v ON_ERROR_STOP=1 -Atc "$2"; }
espera() { for _ in {1..30}; do [[ $(sql "$1" "$2" 2>/dev/null) == "$3" ]] && return 0; sleep 1; done; echo "✖ $1: $2 no arriba a «$3»" >&2; return 1; }
hi_es="SELECT count(*) FROM departaments WHERE id ="

docker compose down -v --remove-orphans
docker compose up -d --wait
sql primari "INSERT INTO departaments VALUES (6, 'Legal', 1000)"
espera replica2 "$hi_es 6" 1;                         echo "✔ Escrit al primari, llegit a la segona rèplica"
if sql replica1 "DELETE FROM departaments" 2>/dev/null; then exit 1; fi
echo "✔ Una rèplica no deixa escriure"
docker compose stop replica1
sql primari "INSERT INTO departaments VALUES (7, 'Formació', 1000)"
sleep 3; espera replica2 "$hi_es 7" 0;                echo "✔ Amb replica1 aturada, replica2 queda enrere (però respon)"
docker compose start replica1
espera replica2 "$hi_es 7" 1;                         echo "✔ Quan torna, la cadena es posa al dia sola"
docker compose stop primari
sql replica1 'SELECT pg_promote()' >/dev/null
sql replica1 "INSERT INTO departaments VALUES (8, 'Premsa', 1000)"
espera replica2 "$hi_es 8" 1;                         echo "✔ El primari ha caigut: replica1 ascendeix i replica2 la segueix"
