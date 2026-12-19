#!/bin/bash
# restaura.sh «AAAA-MM-DD HH:MM:SS+ZZ» — s'executa DINS del contenidor «rescat», com a postgres:
# posa la còpia base al seu lloc i demana tornar a fer tot el que hi ha a l'arxiu fins a aquell moment.
set -Eeuo pipefail
moment=${1:?Cal el moment al qual vols tornar}
[[ $moment =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9:.]{8,15}[+-][0-9]{2}(:[0-9]{2})?$ ]] || { echo "Moment no vàlid: $moment" >&2; exit 2; }
desti=${PGDATA:?}
[[ ! -e $desti/PG_VERSION ]] || { echo "$desti ja té una base: no la sobreescric" >&2; exit 1; }
mkdir -p -- "$desti"
cp -a /copies/base/. "$desti/"
chmod 700 -- "$desti"
cat >>"$desti/postgresql.auto.conf" <<CONF
restore_command = 'cp /arxiu/%f %p'
recovery_target_time = '$moment'
recovery_target_action = 'promote'
CONF
touch -- "$desti/recovery.signal"
echo "A punt: en engegar, tornarà fins a $moment"
