#!/bin/bash
# simulacre.sh — el laboratori 3 sencer, sol: còpia, desastre i rescat. Comprova que torna el que ha de tornar.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
sql()  { docker compose exec -T "$1" psql -X -U postgres -d empresa -v ON_ERROR_STOP=1 -Atc "$2"; }
dins() { docker compose exec -T -u postgres bd "$@"; }

docker compose --profile rescat down -v --remove-orphans
docker compose up -d --wait bd
dins psql -X -q -U postgres -d empresa -v ON_ERROR_STOP=1 -f /base/esquema.sql -f /base/dades.sql

echo "1. Còpia base, i comprovar-la"
dins pg_basebackup -U postgres -D /copies/base -c fast -X stream
dins pg_verifybackup /copies/base

echo "2. La feina continua després de la còpia: un tiquet nou"
sql bd "INSERT INTO tiquets VALUES (10, 2, 'Creat després de la còpia', 3, 'obert', now())"
sleep 2; abans=$(sql bd 'SELECT now()'); sleep 2

echo "3. El desastre: un DELETE sense WHERE"
sql bd 'DELETE FROM tiquets'
[[ $(sql bd 'SELECT count(*) FROM tiquets') == 0 ]]
wal=$(sql bd 'SELECT pg_walfile_name(pg_switch_wal())')
for _ in {1..30}; do dins test -f "/arxiu/$wal" && break; sleep 1; done
dins test -f "/arxiu/$wal"

echo "4. Rescat en un altre servidor, fins a $abans"
docker compose run --rm -T -u postgres --no-deps -v "$PWD/restaura.sh:/restaura.sh:ro" --entrypoint bash rescat /restaura.sh "$abans"
docker compose up -d --wait rescat
tornats=$(sql rescat 'SELECT count(*) FROM tiquets')
nou=$(sql rescat 'SELECT assumpte FROM tiquets WHERE id = 10')
echo "Tiquets recuperats: $tornats. El número 10: «$nou»"
[[ $tornats == 10 && $nou == 'Creat després de la còpia' ]]
echo "✔ Rescat correcte. Esborra-ho tot amb: docker compose --profile rescat down -v"
