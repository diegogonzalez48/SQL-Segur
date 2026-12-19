#!/bin/bash
# primari.sh — el primer cop que s'engega el primari: un usuari que només pot replicar, i d'on pot venir.
set -Eeuo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d postgres -v clau="$(</run/secrets/clau_replica)" <<'SQL'
CREATE ROLE replicador LOGIN REPLICATION PASSWORD :'clau';
SQL
echo 'host replication replicador samenet scram-sha-256' >>"$PGDATA/pg_hba.conf"
