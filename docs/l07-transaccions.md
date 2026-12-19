# L7 · Canvis i transaccions

!!! abstract "En 1 minut"
    Un `UPDATE` o un `DELETE` sense `WHERE` afecta **tota la taula**. El cinturó de seguretat és la **transacció**: obres amb
    `BEGIN`, mires com ha quedat i decideixes: `COMMIT` per confirmar o `ROLLBACK` per desfer.

## Demo

<div class="demo" data-demo="l07-transaccions"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l07-transaccions.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l07-transaccions.txt"
        ```

## El ritual abans de canviar res

```sql
BEGIN;
SELECT COUNT(*) FROM tiquets WHERE estat = 'obert' AND creat_el < '2026-12-10';   -- 1. quantes en tocaré?
UPDATE tiquets SET prioritat = 5 WHERE estat = 'obert' AND creat_el < '2026-12-10'; -- 2. el mateix WHERE
SELECT id, prioritat FROM tiquets WHERE estat = 'obert';                          -- 3. ha quedat com volia?
COMMIT;                                                                           -- 4. o ROLLBACK
```

## Les quatre garanties: ACID

| | Vol dir |
| --- | --- |
| **A**tomicitat | Tot o res |
| **C**onsistència | Es compleixen totes les regles |
| **I**solament | Les altres sessions no veuen canvis a mitges |
| **D**urabilitat | Després del `COMMIT`, ni un tall de llum ho perd |

## Dues persones alhora

| Problema | Exemple | Solució |
| --- | --- | --- |
| Canvi perdut | Tots dos llegeixen 100 i hi resten 10 | `UPDATE … SET x = x - 10`, o `SELECT … FOR UPDATE` |
| Espera llarga | Algú ha fet `BEGIN` i se n'ha anat a esmorzar | Transaccions curtes; `lock_timeout` |
| Abraçada mortal | A espera B i B espera A | El motor en cancel·la una: torna-ho a provar |

```sql
BEGIN;
SELECT pressupost FROM departaments WHERE id = 3 FOR UPDATE;    -- me la reservo
UPDATE departaments SET pressupost = pressupost - 5000 WHERE id = 3;
COMMIT;
```

!!! danger "🔒 Seguretat: frens per a les presses"
    - MariaDB: `mariadb --safe-updates` es nega a fer un `UPDATE` o `DELETE` sense clau ni límit.
    - PostgreSQL: `\set AUTOCOMMIT off` al teu `~/.psqlrc` fa que res sigui definitiu fins al `COMMIT`.
    - Per mirar dades de producció, un usuari que **només pugui llegir** ([L9](l09-rols.md)).

    I si ja s'ha confirmat? Toca restaurar: [lab 3](labs/lab3-rescat.md).

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `current transaction is aborted` (PostgreSQL) | Una ordre ha fallat dins de la transacció | `ROLLBACK` i tornar a començar |
| A MariaDB, el `ROLLBACK` no desfà un `DROP TABLE` | El DDL hi confirma sol | Còpia abans. A PostgreSQL sí que es desfà |
| Una ordre es queda penjada | Espera un bloqueig | Mirar qui el té: `pg_stat_activity`, `SHOW PROCESSLIST` |

## Comprova què has après

??? question "En una transferència, per què les dues ordres han d'anar en una transacció?"
    Si falla la segona, els diners han sortit d'un compte i no han arribat a l'altre.

## Repte

Passa tots els tiquets oberts de l'Oriol a en Pere, i comprova abans i després quants en té cadascun.

??? success "Solució"
    ```sql
    BEGIN;
    SELECT empleat_id, COUNT(*) FROM tiquets WHERE estat = 'obert' AND empleat_id IN (4, 8) GROUP BY empleat_id;
    UPDATE tiquets SET empleat_id = 4 WHERE estat = 'obert' AND empleat_id = 8;
    SELECT empleat_id, COUNT(*) FROM tiquets WHERE estat = 'obert' AND empleat_id IN (4, 8) GROUP BY empleat_id;
    COMMIT;
    ```
