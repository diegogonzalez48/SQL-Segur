# A3 · Còpies de seguretat

!!! abstract "En 1 minut"
    Una còpia que no s'ha restaurat mai és una esperança. Hi ha còpies **lògiques** (un fitxer amb les ordres per refer la base) i **físiques** (els
    fitxers del servidor). Amb les físiques i el registre de canvis es pot tornar a **qualsevol moment**.

## Lògica o física?

| | Lògica | Física + registre |
| --- | --- | --- |
| Eina PostgreSQL | `pg_dump` | `pg_basebackup` i WAL, o pgBackRest |
| Eina MariaDB | `mariadb-dump` | `mariadb-backup` i registre binari |
| Restaurar una sola taula | Fàcil | Restaurant-la a part |
| Canviar de versió | Sí | No |
| Bases grans | Lenta | Ràpida |
| Tornar a les 11:42 | No: només a l'hora de la còpia | **Sí** |

## Còpia lògica

=== "PostgreSQL"

    ```bash
    docker compose exec -T postgres pg_dump -U postgres -Fc empresa > empresa.dump
    docker compose exec -T postgres pg_dumpall -U postgres --globals-only > rols.sql      # els usuaris van a part!

    docker compose exec -T postgres createdb -U postgres prova
    docker compose exec -T postgres pg_restore -U postgres -d prova --exit-on-error < empresa.dump
    ```

=== "MariaDB"

    ```bash
    docker compose exec -T mariadb sh -c \
      'mariadb-dump --single-transaction --routines --events -uroot -p"$(cat /run/secrets/clau_admin)" empresa' > empresa.sql
    ```
    `--single-transaction` fa la còpia coherent sense aturar ningú. Els usuaris: `mariadb-dump --system=users`.

## Comprovar-la de debò

```bash
docker compose exec postgres psql -U postgres -d prova -c 'SELECT COUNT(*) FROM tiquets'
docker compose exec postgres dropdb -U postgres prova
```

Fes-ho cada mes, amb el cronòmetre. El resultat no és «funciona»: són **minuts**.

## El pla, en números

| | Pregunta | Exemple |
| --- | --- | --- |
| **RPO** | Quanta feina puc perdre? | 5 min: cal arxivar el WAL |
| **RTO** | Quant puc estar aturat? | 2 h: cal haver-ho assajat |
| **3-2-1** | 3 còpies, 2 suports, 1 fora | I una que no es pugui esborrar |

!!! danger "🔒 Seguretat: la còpia té les mateixes dades que la base"
    - **Xifra-la**: `pg_dump … | age -r CLAU_PUBLICA > empresa.dump.age`, amb la clau privada en un altre lloc.
    - Un compte només per fer còpies: `GRANT pg_read_all_data TO copies;`
    - El programari de segrest busca les còpies primer. Una ha de ser immutable o fora de línia.
    - El dret de supressió també hi arriba: defineix quant temps es guarden.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| En restaurar falten usuaris | `pg_dump` no els inclou | `pg_dumpall --globals-only` |
| La còpia fa dies que pesa 0 octets | Ningú mira el resultat | `set -o pipefail`, i comprovar-la |
| El WAL omple el disc | `archive_command` falla i el motor els guarda tots | Vigilar `pg_stat_archiver` |

## Pràctica

El [lab 3](../labs/lab3-rescat.md): tornar al segon anterior a un `DELETE`.
