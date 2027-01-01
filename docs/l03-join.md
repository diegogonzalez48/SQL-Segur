# L3 · Unir taules

!!! abstract "En 1 minut"
    Les dades es reparteixen en taules per no repetir-les, i `JOIN` les torna a ajuntar. `JOIN` només deixa els que **tenen
    parella**; `LEFT JOIN` conserva **tots els de l'esquerra**. La majoria d'informes incorrectes confonen un amb l'altre.

## Demo

<div class="demo" data-demo="l03-join"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l03-join.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l03-join.txt"
        ```

## Quin necessites?

[![JOIN deixa fora qui no té departament; LEFT JOIN el conserva amb NULL](assets/images/join-o-left-join.svg){ width="800" loading=lazy }](assets/images/join-o-left-join.svg)

| Pregunta | Unió |
| --- | --- |
| Empleats **amb** departament | `empleats JOIN departaments` |
| **Tots** els empleats, i el departament si en tenen | `empleats LEFT JOIN departaments` |
| Departaments **sense** ningú | `LEFT JOIN … WHERE e.id IS NULL`, o `NOT EXISTS` |
| Qui mana a qui | La taula amb ella mateixa |
| Totes les combinacions | `CROSS JOIN` |

```sql
SELECT t.id, t.assumpte, e.nom, COALESCE(d.nom, '(cap)') AS departament
FROM tiquets t
JOIN empleats e ON e.id = t.empleat_id                  -- sempre hi és: no pot ser NULL
LEFT JOIN departaments d ON d.id = e.departament_id     -- pot no tenir-ne
WHERE t.estat <> 'tancat'
ORDER BY t.prioritat DESC, t.creat_el;
```

Posa **àlies curts** i escriu sempre de quina taula és cada columna.

!!! warning "La condició que espatlla un `LEFT JOIN`"
    Una condició de la taula de la dreta, al `WHERE`, elimina les files sense parella. Ha d'anar a l'`ON`:

    ```sql
    -- tots els empleats, amb els seus tiquets oberts si en tenen
    SELECT e.nom, t.assumpte FROM empleats e LEFT JOIN tiquets t ON t.empleat_id = e.id AND t.estat = 'obert';
    ```

!!! danger "🔒 Seguretat: un JOIN oblidat pot tombar el servidor"
    Dues taules d'un milió de files sense condició són un bilió de combinacions. Als comptes d'aplicació, posa-hi un límit de
    temps: `statement_timeout` a PostgreSQL, `max_statement_time` a MariaDB.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| Falten empleats | `JOIN` amb una columna que pot ser NULL | `LEFT JOIN` |
| Surten files repetides | Un empleat té dos equips | És correcte. `DISTINCT` o agrupar, segons la pregunta |
| `column reference "id" is ambiguous` | Dues taules tenen `id` | `e.id` |

## Comprova què has après

??? question "Vols comptar quants tiquets té cada empleat, també els que en tenen zero. Quina unió?"
    `empleats LEFT JOIN tiquets`, i `COUNT(t.id)`, no `COUNT(*)`: amb `*`, qui no en té comptaria 1.

## Reptes

1. Cada equip amb el nom i el departament de qui el té. Els servidors també hi han de sortir.
2. Empleats que no han obert mai cap tiquet.

??? success "Solució"
    ```sql
    SELECT q.nom, e.nom AS empleat, d.nom AS departament
    FROM equips q LEFT JOIN empleats e ON e.id = q.empleat_id LEFT JOIN departaments d ON d.id = e.departament_id ORDER BY q.nom;

    SELECT e.nom FROM empleats e WHERE NOT EXISTS (SELECT 1 FROM tiquets t WHERE t.empleat_id = e.id);
    ```
