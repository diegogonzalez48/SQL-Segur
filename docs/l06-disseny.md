# L6 · Taules, claus i regles

!!! abstract "En 1 minut"
    Una bona taula **no deixa entrar disbarats**. Les regles (claus, `NOT NULL`, `CHECK`, `UNIQUE`) es posen a la base de dades i no
    només a l'aplicació, perquè a la base hi entren moltes aplicacions… i persones amb pressa.

## Demo

<div class="demo" data-demo="l06-disseny"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l06-disseny.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l06-disseny.txt"
        ```

## De la idea a les taules

1. **Una taula per cada cosa** (empleat, tiquet, equip), i una fila per cada exemplar.
2. **Cada dada, en un sol lloc.** El nom del departament és a `departaments`; als empleats només hi ha el seu número.
3. **Un a molts:** la clau forana va al costat dels molts (`tiquets.empleat_id`).
4. **Molts a molts:** una taula al mig.

```sql
CREATE TABLE projectes (id INTEGER PRIMARY KEY, nom VARCHAR(60) NOT NULL UNIQUE);
CREATE TABLE participacions (
  empleat_id  INTEGER NOT NULL REFERENCES empleats (id),
  projecte_id INTEGER NOT NULL REFERENCES projectes (id),
  hores       INTEGER NOT NULL CHECK (hores > 0),
  PRIMARY KEY (empleat_id, projecte_id)            -- ningú hi pot ser dos cops
);
```

| Senyal d'alarma | Què passarà | Solució |
| --- | --- | --- |
| Columnes `telefon1`, `telefon2`, `telefon3` | En caldrà una quarta | Una taula `telefons` |
| `'2,5,7'` en una columna | No es pot unir ni comprovar | Una taula al mig |
| El nom del client a cada factura | Se'n canviaran unes i no les altres | Clau forana |

## Les regles

| Regla | Impedeix |
| --- | --- |
| `PRIMARY KEY` | Files repetides o sense identificar |
| `FOREIGN KEY` | Referències a coses que no existeixen |
| `NOT NULL` | Deixar-se dades obligatòries |
| `UNIQUE` | Dos usuaris iguals |
| `CHECK` | Valors impossibles |

I què passa quan s'esborra el pare: `ON DELETE RESTRICT` (no deixa), `SET NULL` (queda orfe) o `CASCADE` (**s'esborra tot el que
en penja**: pensa-t'ho).

## Tipus

| Dada | Tipus | No facis |
| --- | --- | --- |
| Diners | `NUMERIC(10,2)` | `FLOAT`: 0,1 + 0,2 no són 0,3 |
| Data i hora | `TIMESTAMPTZ` (PostgreSQL), `DATETIME` en UTC (MariaDB) | Text |
| Codi postal, telèfon | `VARCHAR` | Número: es perd el zero inicial |
| Contrasenya | El **resum** (scrypt, Argon2) | La contrasenya ([L11](l11-connexions.md)) |

!!! danger "🔒 Seguretat: el que no es desa no es pot robar"
    Abans de crear una columna amb dades personals, pregunta't si cal. El RGPD en diu **minimització**. La data de naixement
    sencera per saber si és major d'edat? N'hi ha prou amb un sí o no.

## Canviar una taula que ja té dades

```sql
ALTER TABLE empleats ADD COLUMN extensio VARCHAR(5);
ALTER TABLE empleats ADD CONSTRAINT extensio_valida CHECK (extensio LIKE '1%');
```

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| No es pot crear la clau forana | Ja hi ha files que no la compleixen | Buscar-les amb `NOT EXISTS` i arreglar-les abans |
| MariaDB ignora `REFERENCES` | El motor de la taula no és InnoDB | `ENGINE=InnoDB` (el de sempre) |
| Números de clau amb forats | Els comptadors no tornen enrere | És normal. No els facis servir per comptar |

## Comprova què has après

??? question "Si l'aplicació ja comprova que la prioritat sigui d'1 a 5, cal el `CHECK`?"
    Sí. Demà hi escriurà un guió d'importació, o algú des de la consola.

## Repte

Dissenya el préstec d'equips: qui té què, des de quan i quan ho ha tornat. Un equip no pot estar deixat a dues persones alhora.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE TABLE prestecs (
      id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      equip_id   INTEGER NOT NULL REFERENCES equips (id),
      empleat_id INTEGER NOT NULL REFERENCES empleats (id),
      des_de     DATE NOT NULL DEFAULT current_date,
      tornat_el  DATE,
      CHECK (tornat_el >= des_de)
    );
    CREATE UNIQUE INDEX un_prestec_actiu ON prestecs (equip_id) WHERE tornat_el IS NULL;
    ```
    L'índex únic **parcial** només mira els préstecs actius. MariaDB no en té: s'hi fa amb un disparador.
