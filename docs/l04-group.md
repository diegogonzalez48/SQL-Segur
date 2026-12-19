# L4 · Agrupar i comptar

!!! abstract "En 1 minut"
    `GROUP BY` fa piles de files iguals, i `COUNT`, `SUM` o `AVG` en treuen **una** de cada pila. `WHERE` tria files **abans** de fer
    les piles; `HAVING` tria piles **després**.

## Demo

<div class="demo" data-demo="l04-group"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l04-group.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l04-group.txt"
        ```

## Les funcions

| Funció | Compta els NULL? |
| --- | --- |
| `COUNT(*)` | Sí: compta files |
| `COUNT(col)` | No |
| `COUNT(DISTINCT col)` | No, i tampoc els repetits |
| `SUM`, `AVG`, `MIN`, `MAX` | No. Sense files, donen NULL (i `COUNT`, 0) |

```sql
SELECT d.nom, COUNT(e.id) AS persones, COALESCE(SUM(e.sou), 0) AS cost
FROM departaments d LEFT JOIN empleats e ON e.departament_id = d.id
GROUP BY d.id, d.nom
ORDER BY cost DESC;
```

Comptar dues coses alhora amb una condició a dins:

```sql
SELECT usuari,
       SUM(CASE WHEN resultat = 'ok' THEN 1 ELSE 0 END)    AS entrades,
       SUM(CASE WHEN resultat = 'error' THEN 1 ELSE 0 END) AS errors
FROM accessos GROUP BY usuari ORDER BY errors DESC;
```

!!! danger "🔒 Seguretat: la recepta per trobar atacs"
    `GROUP BY` + `HAVING COUNT(*) >= n` és el detector més senzill que hi ha. Canviant per què agrupes, trobes atacs diferents:

    | Agrupa per | Troba |
    | --- | --- |
    | `ip` | Força bruta des d'un lloc |
    | `ip` i compta `DISTINCT usuari` | Un atacant que prova molts comptes |
    | `usuari` i compta `DISTINCT ip` | Un compte atacat des de molts llocs |

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `must appear in the GROUP BY clause` | Una columna sense agrupar ni resumir | Afegir-la al `GROUP BY` o resumir-la |
| MariaDB no protesta i dona un nom qualsevol | Per defecte, ho permet | `SET sql_mode = CONCAT(@@sql_mode, ',ONLY_FULL_GROUP_BY')` |
| Els totals surten inflats | S'han unit dues taules «de molts» | Agrupar cadascuna abans d'unir-les ([L5](l05-subconsultes.md)) |
| `aggregate functions are not allowed in WHERE` | Filtre sobre un resum | `HAVING` |

## Comprova què has après

??? question "`COUNT(*)` amb un `LEFT JOIN` dona 1 a qui no té tiquets. Per què?"
    Perquè hi ha una fila: la de l'empleat, amb els camps del tiquet a NULL. `COUNT(t.id)` dona 0.

## Reptes

1. Nombre de tiquets per prioritat, només de les prioritats amb més d'un.
2. Departaments on la mitjana de sous supera els 2.200 €.

??? success "Solució"
    ```sql
    SELECT prioritat, COUNT(*) AS quants FROM tiquets GROUP BY prioritat HAVING COUNT(*) > 1 ORDER BY prioritat;

    SELECT d.nom, ROUND(AVG(e.sou), 2) AS mitjana
    FROM departaments d JOIN empleats e ON e.departament_id = d.id GROUP BY d.id, d.nom HAVING AVG(e.sou) > 2200;
    ```
