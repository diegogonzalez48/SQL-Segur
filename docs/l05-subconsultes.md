# L5 · Subconsultes i finestres

!!! abstract "En 1 minut"
    Una consulta pot fer servir el resultat d'una altra. Amb `WITH`, cada pas té nom i es llegeix com una recepta. Les
    **finestres** (`OVER`) comparen cada fila amb les del seu grup sense perdre'n el detall: la primera, l'anterior, la posició.

## Demo

<div class="demo" data-demo="l05-subconsultes"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l05-subconsultes.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l05-subconsultes.txt"
        ```

## Quina eina?

| Vull | Eina |
| --- | --- |
| Comparar amb un sol valor | `WHERE sou > (SELECT AVG(sou) …)` |
| Saber si existeix | `EXISTS (…)`, `NOT EXISTS (…)` |
| Fer-ho per passos | `WITH pas1 AS (…), pas2 AS (…) SELECT …` |
| El primer de cada grup | `ROW_NUMBER()` o `RANK()` |
| La fila anterior o la següent | `LAG()`, `LEAD()` |
| Un total acumulat | `SUM(x) OVER (ORDER BY data)` |
| Una jerarquia | `WITH RECURSIVE` |

Les finestres es calculen després del `WHERE`: per filtrar-ne el resultat cal un pas més.

```sql
WITH classificats AS (
  SELECT nom, departament_id, sou, RANK() OVER (PARTITION BY departament_id ORDER BY sou DESC) AS posicio
  FROM empleats WHERE departament_id IS NOT NULL
)
SELECT * FROM classificats WHERE posicio = 1;
```

| Funció, amb 3100, 2600, 2600, 2000 | Dona |
| --- | --- |
| `ROW_NUMBER()` | 1, 2, 3, 4 |
| `RANK()` | 1, 2, 2, 4 |
| `DENSE_RANK()` | 1, 2, 2, 3 |

!!! danger "🔒 Seguretat: «ha entrat després de fallar»"
    Amb `LAG` es veu si un accés correcte ve just després d'un error de la mateixa adreça. És la diferència entre un intent i un
    incident. Ho faràs servir al [lab 2](labs/lab2-incident.md).

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `more than one row returned by a subquery` | S'esperava un valor i en surten més | `IN`, o un `MAX`/`MIN` |
| `window functions are not allowed in WHERE` | Es calculen després | Un `WITH` i filtrar a fora |
| Una recursiva no acaba | Hi ha un cicle a les dades | Limitar el nivell: `WHERE q.nivell < 20` |

## Comprova què has après

??? question "Vols l'empleat que cobra més de cada departament. Per què no serveix `LIMIT 1`?"
    Perquè talla el resultat sencer, no cada grup. I amb empats, en perdries.

## Reptes

1. El tiquet més recent de cada empleat.
2. Cada departament amb el que se'n va en sous i quin percentatge és del total.

??? success "Solució"
    ```sql
    WITH t AS (SELECT empleat_id, assumpte, creat_el, ROW_NUMBER() OVER (PARTITION BY empleat_id ORDER BY creat_el DESC) AS n FROM tiquets)
    SELECT e.nom, t.assumpte, t.creat_el FROM t JOIN empleats e ON e.id = t.empleat_id WHERE t.n = 1 ORDER BY e.nom;

    SELECT d.nom, SUM(e.sou) AS cost, ROUND(100 * SUM(e.sou) / SUM(SUM(e.sou)) OVER (), 1) AS percentatge
    FROM departaments d JOIN empleats e ON e.departament_id = d.id GROUP BY d.id, d.nom ORDER BY cost DESC;
    ```
