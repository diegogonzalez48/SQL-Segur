#!/bin/bash
# replica.sh ORIGEN RANURA — el primer cop copia l'origen; després, només el segueix.
set -Eeuo pipefail
origen=${1:?} ranura=${2:?}
export PGDATA=${PGDATA:?}
if [[ ! -s $PGDATA/PG_VERSION ]]; then
  PGPASSWORD=$(</run/secrets/clau_replica)
  export PGPASSWORD
  # -R escriu la configuració de rèplica; -C -S creen la ranura que fa que l'origen guardi el que falti.
  pg_basebackup -h "$origen" -U replicador -D "$PGDATA" -R -X stream -C -S "$ranura"
  chmod 700 "$PGDATA"
  unset PGPASSWORD
fi
exec postgres
