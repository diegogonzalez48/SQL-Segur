# L0 · Què és SQL? El laboratori

!!! abstract "En 1 minut"
    **SQL** és el llenguatge per demanar coses a una base de dades: dius **què** vols i el motor decideix **com** buscar-ho. El
    llenguatge és un estàndard, però cada motor hi posa el seu accent. Aquí en farem servir dos.

## Engegar el laboratori

```bash
git clone https://github.com/diegogonzalez48/SQL-Segur.git
cd SQL-Segur/exemples
./prepara.sh
```

El guió crea una clau d'administrador aleatòria, engega els dos motors i hi carrega la base `empresa`. Per entrar-hi:

=== "PostgreSQL"

    ```bash
    docker compose exec postgres psql -U postgres empresa
    ```

    | Ordre | Què fa |
    | --- | --- |
    | `\dt` | Llista les taules |
    | `\d empleats` | Columnes i regles d'una taula |
    | `\x` | Una columna per línia (files molt amples) |
    | `\q` | Surt |

=== "MariaDB"

    ```bash
    docker compose exec mariadb sh -c 'mariadb -uroot -p"$(cat /run/secrets/clau_admin)" empresa'
    ```

    | Ordre | Què fa |
    | --- | --- |
    | `SHOW TABLES;` | Llista les taules |
    | `DESCRIBE empleats;` | Columnes d'una taula |
    | `\G` en lloc de `;` | Una columna per línia |
    | `exit` | Surt |

Si ho trenques: `python3 demos/demo.py --carrega` deixa la base com al principi. Per esborrar-ho tot, `docker compose down -v`.

## Demo: el mateix llenguatge, dos motors

<div class="demo" data-demo="l00-dos-motors"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l00-dos-motors.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l00-dos-motors.txt"
        ```

## Les cinc taules

| Taula | Què hi ha | Columnes | Lligada amb |
| --- | --- | --- | --- |
| `departaments` | 5 departaments | `id`, `nom`, `pressupost` | — |
| `empleats` | 10 persones | `id`, `nom`, `usuari`, `departament_id`, `cap_id`, `sou`, `data_alta` | El seu departament i el seu cap (un altre empleat) |
| `equips` | 8 ordinadors | `id`, `nom`, `tipus`, `empleat_id` | Qui el té, si el té algú |
| `tiquets` | 9 incidències | `id`, `empleat_id`, `assumpte`, `prioritat`, `estat`, `creat_el`, `tancat_el` | Qui l'ha obert |
| `accessos` | 12 inicis de sessió | `id`, `usuari`, `ip`, `moment`, `resultat` | Cap |

```text
 departaments ──< empleats >── cap (un altre empleat)
                     │
                     ├──< equips
                     └──< tiquets             ──<  vol dir «un a molts»
```

`accessos` no està lligada a `empleats` a propòsit: hi ha intents amb usuaris que no existeixen.

!!! danger "🔒 Seguretat: mira què publiques"
    Al `compose.yaml`, els ports són `127.0.0.1:5432:5432`. Sense el `127.0.0.1:`, la base quedaria oberta a tota la xarxa de
    l'aula, i Docker passa per davant del tallafocs. Hi ha robots que busquen bases obertes tot el dia.

## Els grups d'ordres

| Grup | Ordres | Per a què |
| --- | --- | --- |
| Consulta | `SELECT` | Llegir |
| DML | `INSERT`, `UPDATE`, `DELETE` | Canviar dades |
| DDL | `CREATE`, `ALTER`, `DROP` | Canviar l'estructura |
| DCL | `GRANT`, `REVOKE` | Donar i treure permisos |
| Transaccions | `BEGIN`, `COMMIT`, `ROLLBACK` | Confirmar o desfer |

## Comprova què has après

??? question "Per què `'Hola, ' || 'Anna'` dona resultats diferents?"
    A l'estàndard i a PostgreSQL, `||` ajunta textos. A MariaDB, per defecte, vol dir OR. `CONCAT` funciona als dos.

??? question "PostgreSQL es nega a comparar un text amb un número. És una nosa?"
    És una protecció. MariaDB converteix el text a 0 i **totes** les files coincideixen: un error que pot saltar-se un control.
