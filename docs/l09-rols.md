# L9 · Rols i mínim privilegi

!!! abstract "En 1 minut"
    Tot comença **prohibit**. Es dona permís a un **rol** (suport, web, informes), no a cada persona, i les persones entren i surten
    del rol. L'aplicació web té el seu, i **mai** no és l'administrador ni la propietària de les taules.

## Demo

<div class="demo" data-demo="l09-rols"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l09-rols.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l09-rols.txt"
        ```

## Pensa-ho en una taula

| Rol | `empleats` | `tiquets` | `accessos` |
| --- | --- | --- | --- |
| `suport` | Llegir `id`, `nom` | Llegir, crear, modificar | — |
| `rrhh` | Llegir, modificar | — | — |
| `web` | Llegir `id`, `nom`, `usuari` | Llegir, crear | Crear |
| `seguretat` | Llegir `usuari` | — | Llegir |

Després, traduir-la és mecànic:

```sql
CREATE ROLE seguretat;
GRANT SELECT ON accessos TO seguretat;
GRANT SELECT (usuari) ON empleats TO seguretat;
```

## Diferències entre motors

| | PostgreSQL | MariaDB |
| --- | --- | --- |
| Usuari i rol | El mateix: un rol amb `LOGIN` | Coses diferents |
| Activar el rol | Automàtic | `SET DEFAULT ROLE suport FOR pere;` |
| D'on pot venir | `pg_hba.conf` | Dins del nom: `pere@'10.10.10.%'` |
| Taules futures | `ALTER DEFAULT PRIVILEGES … GRANT SELECT ON TABLES TO informes;` | `GRANT SELECT ON empresa.* TO informes;` |
| Veure permisos | `\dp tiquets` | `SHOW GRANTS FOR pere;` |
| Només lectura | `GRANT pg_read_all_data TO informes;` | `GRANT SELECT ON *.* TO informes;` |

## Permisos que equivalen a ser administrador

| Motor | Permís | Per què |
| --- | --- | --- |
| PostgreSQL | `SUPERUSER`, `pg_execute_server_program`, `pg_write_server_files` | Executen ordres o escriuen fitxers al servidor |
| PostgreSQL | Ser **propietari** d'una taula | La pot esborrar i donar-hi permisos |
| MariaDB | `FILE`, `SUPER`, `GRANT OPTION`, `ALL ON *.*` | Llegeixen fitxers, canvien la configuració o reparteixen permisos |

!!! danger "🔒 Seguretat: el compte de l'aplicació"
    - Un compte **per aplicació**, i un altre per a les migracions d'esquema.
    - Només les taules i columnes que fa servir. Si només llegeix: `ALTER ROLE web SET default_transaction_read_only = on`.
    - Un límit de temps i de connexions.

    Així, una injecció SQL es queda en ensurt.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| En Pere té el rol i no pot fer res (MariaDB) | El rol no està actiu | `SET DEFAULT ROLE` |
| `permission denied for schema` (PostgreSQL) | Falta el permís d'entrar a l'esquema | `GRANT USAGE ON SCHEMA …` |
| No es pot esborrar un usuari | És propietari d'alguna cosa | `REASSIGN OWNED BY pere TO admin; DROP OWNED BY pere;` |

## Comprova què has après

??? question "Per què donar permisos a rols i no a persones?"
    Quan algú canvia de feina, es treu d'un rol i s'afegeix a un altre. Amb permisos personals, sempre en queda algun d'oblidat.

??? question "Una aplicació es connecta com a `postgres` «perquè així no falla res». Què li dius?"
    Que una sola consulta vulnerable pot donar tota la base, i fins i tot el servidor.

## Repte

Crea el rol `informes`: pot llegir tiquets i departaments, però ni sous ni usuaris. Crea-hi un usuari i **demostra** amb dues ordres que
falla el que ha de fallar.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE ROLE informes;
    GRANT SELECT ON tiquets, departaments TO informes;
    CREATE ROLE quim LOGIN PASSWORD '…' IN ROLE informes;
    SET ROLE quim;                    -- prova-ho sense sortir
    SELECT COUNT(*) FROM tiquets;     -- bé
    SELECT sou FROM empleats;         -- permission denied
    RESET ROLE;
    ```
