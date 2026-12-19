# L1 · Triar files i columnes

!!! abstract "En 1 minut"
    `SELECT` tria **columnes**, `WHERE` tria **files**, `ORDER BY` les ordena i `LIMIT` en talla unes quantes. Amb aquestes quatre
    paraules ja es respon la meitat de les preguntes del dia a dia.

## Demo

<div class="demo" data-demo="l01-select"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l01-select.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l01-select.txt"
        ```

## L'ordre en què s'escriu i en què s'executa

| S'escriu | S'executa |
| --- | --- |
| 1. `SELECT` columnes | 5è |
| 2. `FROM` taula | 1r |
| 3. `WHERE` condició | 2n |
| 4. `GROUP BY`, `HAVING` | 3r i 4t |
| 5. `ORDER BY` | 6è |
| 6. `LIMIT` | 7è |

Per això un àlies creat al `SELECT` es pot fer servir a l'`ORDER BY` i no al `WHERE`.

## Condicions

| Condició | Significat |
| --- | --- |
| `=`, `<>`, `<`, `>=` | Comparar (`<>` és «diferent») |
| `BETWEEN 1 AND 5` | Entre, tots dos inclosos |
| `IN (2, 3)` | Un de la llista |
| `LIKE 'PT-%'` | Text amb patró: `%` qualsevol cosa, `_` un caràcter |
| `AND`, `OR`, `NOT` | Combinar. `AND` va abans: **posa parèntesis** |

```sql
SELECT DISTINCT tipus FROM equips;                          -- sense repetits
SELECT nom, sou * 14 AS sou_anual FROM empleats;            -- càlculs
SELECT nom FROM empleats ORDER BY sou DESC, nom LIMIT 5 OFFSET 5;   -- la segona pàgina
```

!!! danger "🔒 Seguretat: `SELECT *` ensenya massa"
    En una aplicació, escriu les columnes. Si demà algú afegeix `dni` a la taula, un `SELECT *` el començarà a enviar sense que
    ningú ho hagi decidit. I un `AND`/`OR` sense parèntesis en un control d'accés pot deixar passar qui no toca.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `column "joan" does not exist` | Cometes dobles en un text | Textos amb cometes **simples**: `'joan'` |
| Un apòstrof trenca la consulta | `'L'ERP'` | Es duplica: `'L''ERP'` |
| Els resultats canvien d'ordre | No hi ha `ORDER BY` | Posar-lo sempre que l'ordre importi |
| L'últim dia del mes no surt | `BETWEEN '2026-12-01' AND '2026-12-31'` amb hores | `>= '2026-12-01' AND < '2027-01-01'` |

## Comprova què has après

??? question "Per què no es pot escriure `WHERE sou_anual > 40000` si `sou_anual` és un àlies del `SELECT`?"
    Perquè el `WHERE` s'executa abans. Cal repetir el càlcul o fer servir una subconsulta.

??? question "Què retorna `LIMIT 1` sense `ORDER BY`?"
    Una fila qualsevol. Pot canviar d'un dia per l'altre.

## Reptes

1. Els portàtils assignats a algú, per nom d'equip.
2. Els tres empleats que fa més temps que hi són, sense comptar la Marta.

??? success "Solució"
    ```sql
    SELECT nom FROM equips WHERE tipus = 'portatil' AND empleat_id IS NOT NULL ORDER BY nom;
    SELECT nom, data_alta FROM empleats WHERE usuari <> 'marta.roca' ORDER BY data_alta LIMIT 3;
    ```
