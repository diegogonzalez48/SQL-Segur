# Lab 3 · Un DELETE sense WHERE

| Camp | Valor |
| --- | --- |
| **Objectiu** | Recuperar una base de dades tal com era **un segon abans** d'un desastre |
| **Motor** | PostgreSQL 18 |
| **Lliçons** | L7 i [A3](../ampliacio/a3-copies.md) |
| **Durada** | 1 h 30 min |

## La idea

Una còpia de cada nit perd tot el que s'ha fet avui. PostgreSQL apunta cada canvi en uns fitxers, el **WAL**. Si els arxives, pots agafar la
còpia de la nit i **tornar a fer** els canvis fins al moment que vulguis.

[![Còpia base, registres WAL i recuperació fins al segon d'abans del DELETE](../assets/images/rescat-wal.svg){ width="800" loading=lazy }](../assets/images/rescat-wal.svg)

## 1. Engega el servidor que arxiva

```bash
cd SQL-Segur/exemples/lab3-rescat
docker compose up -d --wait bd
docker compose exec -T -u postgres bd psql -q -U postgres empresa -f /base/esquema.sql -f /base/dades.sql
```

## 2. Còpia base, i comprovar-la

```bash
docker compose exec -u postgres bd pg_basebackup -U postgres -D /copies/base -c fast -X stream
docker compose exec -u postgres bd pg_verifybackup /copies/base
```

## 3. Treballa, i espatlla-ho

```bash
docker compose exec bd psql -U postgres empresa
```
```sql
INSERT INTO tiquets VALUES (10, 2, 'Creat després de la còpia', 3, 'obert', now());
SELECT now();                        -- APUNTA'T AQUESTA HORA, sencera
-- espera uns segons
DELETE FROM tiquets;                 -- ai
SELECT pg_switch_wal();              -- envia a l'arxiu el que faltava
```

## 4. Rescata en un altre servidor

**Mai a sobre de l'original**: si et surt malament, encara el tens.

```bash
docker compose run --rm -u postgres --no-deps -v "$PWD/restaura.sh:/restaura.sh:ro" \
  --entrypoint bash rescat /restaura.sh '2026-12-19 11:42:07.123456+01'
docker compose up -d --wait rescat
docker compose exec rescat psql -U postgres empresa -c 'SELECT COUNT(*) FROM tiquets'
```

Han de ser **10**: els 9 de la còpia i el que vas crear després.

```bash title="exemples/lab3-rescat/restaura.sh"
--8<-- "exemples/lab3-rescat/restaura.sh"
```

## 5. Tornar les dades al seu lloc

L'empresa ha continuat treballant a l'original. No el substitueixes: en tornes només la taula perduda.

```bash
docker compose exec -T rescat pg_dump -U postgres --data-only --table=tiquets empresa |
  docker compose exec -T bd psql -U postgres empresa
```

## 6. El simulacre sencer, sol

`./simulacre.sh` fa tot el laboratori i comprova el resultat. Cronometra'l: aquest és el teu **RTO** (temps per tornar a funcionar). I el que
perdries si el servidor desaparegués ara, el teu **RPO**.

??? example "simulacre.sh"
    ```bash title="exemples/lab3-rescat/simulacre.sh"
    --8<-- "exemples/lab3-rescat/simulacre.sh"
    ```

Per acabar: `docker compose --profile rescat down -v`.

!!! warning "Aquest laboratori no té contrasenyes"
    Fa servir `trust` perquè els contenidors **no tenen xarxa**. Ni l'arxiu ni les còpies haurien de ser al mateix equip que la base.

## Preguntes

1. Per què es restaura a un moment **abans** del `DELETE` i no després?
2. Què passa si falta un fitxer de l'arxiu pel mig?
3. Una rèplica ([A4](../ampliacio/a4-replicacio.md)) t'hauria salvat?
4. Si ningú sap a quina hora va ser, com la trobes? (Pista: [L12](../l12-auditoria.md).)
