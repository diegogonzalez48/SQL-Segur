# L10 · Permisos per fila

!!! abstract "En 1 minut"
    `GRANT` diu quines taules i columnes es poden veure. Però tothom veu **totes les files**. Perquè cadascú vegi només les seves hi ha dues
    eines: una **vista** que filtra (als dos motors) o la **seguretat per files** (RLS), que només té PostgreSQL i no es pot esquivar.

## Demo

<div class="demo" data-demo="l10-files"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l10-files.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l10-files.txt"
        ```

## Vista o RLS?

| | Vista | RLS (PostgreSQL) |
| --- | --- | --- |
| On és la regla | En un objecte a part | A la taula |
| Si algú consulta la taula directament | Ho veu tot (cal no donar-n'hi permís) | Només veu les seves files |
| `UPDATE` i `DELETE` | Amb `WITH CHECK OPTION` | Es filtren sols |
| Quan | Amagar columnes, resums, MariaDB | Aplicacions amb molts clients a la mateixa taula |

## RLS per a una aplicació web

Una aplicació es connecta sempre amb el mateix compte. Qui és l'usuari es diu a cada transacció:

```sql
ALTER TABLE tiquets ENABLE ROW LEVEL SECURITY;
CREATE POLICY del_client ON tiquets TO web
  USING      (empleat_id = current_setting('app.empleat_id')::int)    -- què pot veure i tocar
  WITH CHECK (empleat_id = current_setting('app.empleat_id')::int);   -- com ha de quedar

BEGIN;
SET LOCAL app.empleat_id = '3';      -- LOCAL: s'oblida en acabar la transacció
SELECT * FROM tiquets;
COMMIT;
```

!!! danger "🔒 Seguretat: les quatre maneres de fer-ho malament"
    1. **El propietari i els superusuaris se salten la RLS.** L'aplicació no pot ser propietària. `FORCE ROW LEVEL SECURITY` hi inclou el
       propietari.
    2. **`SET` sense `LOCAL`** amb un grup de connexions compartides: el següent usuari hereta la identitat de l'anterior.
    3. **Una vista sense `security_barrier`** pot deixar que una funció de l'usuari vegi files abans de filtrar-les.
    4. **Activar RLS sense cap política** ho denega tot. Això és bo: falla tancat.

    I prova-ho sempre **amb el compte de l'aplicació**. Com a administrador, sembla que no funcioni.

## Comprova què has après

??? question "En Joan fa `UPDATE tiquets SET prioritat = 5` sense `WHERE`. Què canvia?"
    Només els seus. Per a ell, els altres no existeixen.

??? question "MariaDB no té RLS. Com ho resols?"
    Amb una vista que filtra, i donant permís sobre la vista i no sobre la taula.

## Repte

Fes que cada cap pugui veure els tiquets de les persones que en depenen directament.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE POLICY del_meu_equip ON tiquets FOR SELECT TO caps
      USING (empleat_id IN (SELECT e.id FROM empleats e JOIN empleats c ON c.id = e.cap_id WHERE c.usuari = session_user));
    ```
    Les polítiques se sumen amb OR: aquesta s'afegeix a «els meus». El rol `caps` ha de poder llegir `id`, `cap_id` i `usuari`.
