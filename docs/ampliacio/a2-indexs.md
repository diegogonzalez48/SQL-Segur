# A2 · Índexs i rendiment

!!! abstract "En 1 minut"
    Sense índex, buscar un usuari és llegir el llibre sencer. Amb índex, és anar a la pàgina. Però cada índex s'ha d'actualitzar a cada canvi i
    ocupa lloc: se'n posen **on fan falta**, i això ho diu `EXPLAIN`, no la intuïció.

## Demo

<div class="demo" data-demo="a2-indexs"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/a2-indexs.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/a2-indexs.txt"
        ```

## Llegir un pla

| PostgreSQL | MariaDB (`type`) | Vol dir |
| --- | --- | --- |
| `Seq Scan` | `ALL` | Llegeix tota la taula. En una de petita, és el millor |
| `Index Scan`, `Bitmap Index Scan` | `ref`, `range` | Fa servir l'índex |
| `Index Only Scan` | `Using index` a *Extra* | Ni tan sols ha de mirar la taula |
| `rows=` | `rows` | Quantes files **creu** que sortiran |

`EXPLAIN` calcula. `EXPLAIN ANALYZE` (a MariaDB, `ANALYZE SELECT …`) **l'executa** i dona temps reals: amb un `DELETE`, dins d'una transacció i
`ROLLBACK`.

## Quins índexs

- Les claus primàries i els `UNIQUE` ja en tenen.
- Les **claus foranes**: MariaDB en crea; **PostgreSQL no**.
- El que surt sovint a `WHERE`, `JOIN` i `ORDER BY`, si tria poques files.
- Un de compost serveix d'esquerra a dreta: `(usuari, moment)` val per a `usuari`, no per a `moment` sol.

```sql title="PostgreSQL"
CREATE INDEX CONCURRENTLY tiquets_empleat ON tiquets (empleat_id);       -- sense aturar les escriptures
CREATE INDEX tiquets_pendents ON tiquets (creat_el) WHERE estat <> 'tancat';  -- només una part
CREATE INDEX empleats_nom ON empleats (lower(nom));                      -- sobre una funció
```

## Trobar el problema

| Pregunta | PostgreSQL | MariaDB |
| --- | --- | --- |
| Quines consultes gasten més? | Extensió `pg_stat_statements` | `slow_query_log` |
| Què s'està executant ara? | `pg_stat_activity` | `SHOW FULL PROCESSLIST` |
| Quins índexs no fa servir ningú? | `pg_stat_user_indexes` amb `idx_scan = 0` | `userstat` i `INDEX_STATISTICS` |
| Memòria per a dades | `shared_buffers` (~25 % de la RAM) | `innodb_buffer_pool_size` (fins al 70 % en un servidor dedicat) |

!!! danger "🔒 Seguretat: una consulta lenta també tomba un servei"
    Un cercador que admet `%text%` sobre una taula enorme és una denegació de servei a l'abast de tothom. Posa límits: `LIMIT` sempre,
    `statement_timeout` o `max_statement_time` al compte, i un màxim de connexions.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| Té índex i no el fa servir | Funció sobre la columna, `%` al principi, tipus diferents, o la taula és petita | Índex sobre l'expressió, o reescriure |
| `rows` molt lluny de la realitat | Estadístiques velles | `ANALYZE` |
| Una web fa 200 consultes per pàgina | Una consulta dins d'un bucle | Un `JOIN` |

## Comprova què has après

??? question "Per què no posar un índex a cada columna?"
    Cada `INSERT` i `UPDATE` els ha d'actualitzar tots, i ocupen disc i memòria.

## Repte

Amb els 200.000 accessos de la demo, fes ràpida la consulta «errors de l'última setmana per adreça». Ensenya el pla d'abans i el de després.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE INDEX accessos_errors ON accessos (moment, ip) WHERE resultat = 'error';
    ```
