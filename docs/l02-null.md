# L2 · NULL, textos i dates

!!! abstract "En 1 minut"
    `NULL` no és zero ni un text buit: vol dir **no se sap**. I qualsevol comparació amb el que no se sap dona… no se sap. Per
    això hi ha files que desapareixen dels resultats sense cap error.

## Demo

<div class="demo" data-demo="l02-null"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l02-null.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l02-null.txt"
        ```

## La lògica de tres valors

| Expressió | Resultat | Surt al `WHERE`? |
| --- | --- | --- |
| `NULL = NULL` | desconegut | No |
| `5 <> NULL` | desconegut | No |
| `TRUE OR desconegut` | cert | Sí |
| `FALSE OR desconegut` | desconegut | No |
| `NOT desconegut` | desconegut | No |

```sql
WHERE cap_id IS NULL
WHERE cap_id IS NOT NULL
COALESCE(telefon, mobil, 'sense telèfon')       -- el primer que no és NULL
NULLIF(total, 0)                                -- NULL si és 0: evita dividir per zero
```

## Dates i textos

| Vull | PostgreSQL | MariaDB |
| --- | --- | --- |
| Ara | `now()` | `NOW()` |
| Fa 7 dies | `now() - INTERVAL '7 days'` | `NOW() - INTERVAL 7 DAY` |
| Any | `extract(year FROM d)` | `YEAR(d)` |
| Format | `to_char(d, 'DD/MM/YYYY')` | `DATE_FORMAT(d, '%d/%m/%Y')` |
| Majúscules, llargada | `upper(t)`, `length(t)` | `UPPER(t)`, `CHAR_LENGTH(t)` |
| Sense distingir majúscules | `ILIKE 'anna%'` | `LIKE 'anna%'` |

Escriu les dates sempre com a `'2026-12-19'`: no hi ha dubte de quin és el mes.

!!! danger "🔒 Seguretat: el NULL que amaga un problema"
    «Llista els comptes que no són de cap empleat» amb `NOT IN` i un sol `NULL` a la llista torna **zero files**: sembla que tot
    va bé. En auditories, `NOT EXISTS`.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `= NULL` no troba res | NULL no és igual a res | `IS NULL` |
| `<>` es deixa files | Els NULL no són «diferents» | Afegir `OR x IS NULL` |
| `NOT IN` torna buit | Un NULL dins de la subconsulta | `NOT EXISTS` |
| Una suma dona NULL | `sou + NULL` | `COALESCE(plus, 0)` |

## Comprova què has après

??? question "Quantes files torna `SELECT 1 WHERE NULL <> NULL`?"
    Cap: el resultat és desconegut, i el `WHERE` només deixa passar el que és cert.

## Reptes

1. Els equips que no són de ningú.
2. Les hores que va trigar a tancar-se cada tiquet tancat.

??? success "Solució"
    === "PostgreSQL"
        ```sql
        SELECT nom FROM equips WHERE empleat_id IS NULL;
        SELECT id, round(extract(epoch FROM tancat_el - creat_el) / 3600, 1) AS hores FROM tiquets WHERE tancat_el IS NOT NULL;
        ```
    === "MariaDB"
        ```sql
        SELECT nom FROM equips WHERE empleat_id IS NULL;
        SELECT id, ROUND(TIMESTAMPDIFF(MINUTE, creat_el, tancat_el) / 60, 1) AS hores FROM tiquets WHERE tancat_el IS NOT NULL;
        ```
