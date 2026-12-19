# A4 · Replicació

!!! abstract "En 1 minut"
    Una **rèplica** és un altre servidor que repeteix, al moment, tot el que fa el primari. Si el primari cau, una rèplica ascendeix. Però **no és una
    còpia de seguretat**: un `DELETE` sense `WHERE` també es replica, en mil·lisegons.

## Muntatge en cadena

```text
 primari ──► replica1 ──► replica2
 (escriu)    (llegeix)    (llegeix)
```

```bash
cd SQL-Segur/exemples/replicacio
./prova.sh
```

```text
✔ Escrit al primari, llegit a la segona rèplica
✔ Una rèplica no deixa escriure
✔ Amb replica1 aturada, replica2 queda enrere (però respon)
✔ Quan torna, la cadena es posa al dia sola
✔ El primari ha caigut: replica1 ascendeix i replica2 la segueix
```

??? example "Com es fa una rèplica"
    ```bash title="exemples/replicacio/replica.sh"
    --8<-- "exemples/replicacio/replica.sh"
    ```
    ```yaml title="exemples/replicacio/compose.yaml"
    --8<-- "exemples/replicacio/compose.yaml"
    ```

## Mirar-ne la salut

```sql
-- al primari
SELECT client_addr, state, sync_state, replay_lag FROM pg_stat_replication;
SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS pendent FROM pg_replication_slots;
-- a la rèplica
SELECT pg_is_in_recovery(), now() - pg_last_xact_replay_timestamp() AS endarreriment;
```

## Decisions

| Decisió | Opcions |
| --- | --- |
| **Asíncrona** o síncrona | Ràpida, amb risc de perdre l'últim segon; o segura, i si la rèplica cau, el primari espera |
| Qui decideix l'ascens | Una persona, o Patroni amb tres nodes com a mínim |
| Llegir de les rèpliques | Bé per a informes; pot ser que vegin dades d'ara fa un instant |

**Cervell partit:** si el primari vell torna i continua escrivint, hi ha dues veritats. Abans d'ascendir una rèplica, assegura't que l'altre està
aturat **de debò**.

## MariaDB, en tres ordres

```sql
-- primari (amb --log-bin --server-id=1)
CREATE USER replica@'10.10.10.%' IDENTIFIED BY '…' REQUIRE SSL; GRANT REPLICATION SLAVE ON *.* TO replica@'10.10.10.%';
-- rèplica (amb --server-id=2 --read-only), després de restaurar-hi una còpia
CHANGE MASTER TO MASTER_HOST='10.10.10.31', MASTER_USER='replica', MASTER_PASSWORD='…', MASTER_USE_GTID=slave_pos, MASTER_SSL=1;
START REPLICA; SHOW REPLICA STATUS\G
```

Per repartir escriptures entre diversos nodes, MariaDB té **Galera**. Amb tres nodes com a mínim.

## Bases de dades distribuïdes

| Terme | Vol dir | Exemple |
| --- | --- | --- |
| Fragmentació horitzontal | Unes files aquí i unes altres allà | Clients de cada país al seu servidor |
| Fragmentació vertical | Unes columnes aquí i unes altres allà | Els sous, en una base a part |
| Consultar una altra base | Una taula que en realitat és en un altre servidor | `postgres_fdw`; motors `CONNECT` i Spider a MariaDB |

```sql title="Integrar una base que ja existeix (PostgreSQL)"
CREATE EXTENSION postgres_fdw;
CREATE SERVER vendes FOREIGN DATA WRAPPER postgres_fdw OPTIONS (host '10.10.10.32', dbname 'vendes', sslmode 'verify-full');
CREATE USER MAPPING FOR informes SERVER vendes OPTIONS (user 'lectura', password '…');
CREATE SCHEMA vendes;
IMPORT FOREIGN SCHEMA public LIMIT TO (comandes) FROM SERVER vendes INTO vendes;
```

!!! danger "🔒 Seguretat"
    - L'usuari de replicació **ho veu tot**: compte propi, només des de les adreces de les rèpliques i amb TLS.
    - Les rèpliques necessiten el mateix tallafocs, el mateix xifratge i la mateixa auditoria que el primari.
    - Una ranura d'una rèplica que ja no existeix fa créixer el WAL fins a omplir el disc. `max_slot_wal_keep_size` hi posa límit.

## Comprova què has après

??? question "Tens tres rèpliques. Necessites còpies de seguretat?"
    Sí. Un esborrat, un error de l'aplicació o un segrest es repliquen igual de bé que les dades bones.

## Repte

Atura `replica1` i no la tornis a engegar. Fes que `replica2` segueixi directament el primari.

??? success "Solució"
    Crea una ranura al primari (`SELECT pg_create_physical_replication_slot('ranura2');`), canvia `primary_conninfo` de `replica2` perquè apunti a
    `primari` (`ALTER SYSTEM SET primary_conninfo = '…'`) i recarrega amb `SELECT pg_reload_conf();`.
