# L12 · Auditoria i dades personals

!!! abstract "En 1 minut"
    Quan passa alguna cosa, la pregunta és **qui, què i quan**. Si no ho has deixat preparat abans, no hi ha resposta. I amb dades
    personals no és opcional: el RGPD demana poder demostrar com es protegeixen, i avisar d'una bretxa en 72 hores.

## Demo

<div class="demo" data-demo="l12-auditoria"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l12-auditoria.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l12-auditoria.txt"
        ```

## Què registrar i com

| Vull saber | PostgreSQL | MariaDB |
| --- | --- | --- |
| Qui es connecta i qui falla | `log_connections` | Connector d'auditoria, `CONNECT` |
| Canvis d'estructura i permisos | `log_statement = 'ddl'` | `QUERY_DDL`, `QUERY_DCL` |
| Qui **llegeix** una taula sensible | Extensió **pgAudit** | `QUERY_DML` |
| El valor d'abans i el de després | Disparador | Disparador, o taules versionades |

=== "PostgreSQL: pgAudit"

    ```ini title="postgresql.conf (cal reiniciar)"
    shared_preload_libraries = 'pgaudit'
    ```
    ```sql
    CREATE EXTENSION pgaudit;
    CREATE ROLE auditor NOLOGIN;
    ALTER SYSTEM SET pgaudit.role = 'auditor';
    GRANT SELECT (sou) ON empleats TO auditor;     -- es registra qui llegeix aquesta columna
    SELECT pg_reload_conf();
    ```
    A Ubuntu és el paquet `postgresql-18-pgaudit`. La imatge oficial de Docker no el porta.

=== "MariaDB: taules versionades"

    ```sql
    ALTER TABLE empleats ADD SYSTEM VERSIONING;
    UPDATE empleats SET sou = 5000 WHERE id = 8;
    SELECT nom, sou FROM empleats FOR SYSTEM_TIME AS OF '2026-12-19 09:00:00' WHERE id = 8;
    ```
    Guarda sola totes les versions de cada fila. Recorda que també guarda el que algú ha demanat **esborrar**.

!!! danger "🔒 Seguretat: un registre que es pot esborrar no és una prova"
    Qui audites no ha de poder tocar el registre. Envia'l a un altre equip (Wazuh, Splunk, un servidor de *syslog*). I no hi registris
    contrasenyes: `log_statement = 'all'` escriu sencer qualsevol `ALTER ROLE … PASSWORD`.

## Dades personals a la pràctica

| Principi del RGPD | A la base de dades |
| --- | --- |
| Minimització | No crear la columna |
| Limitació del termini | Una tasca que esborra o anonimitza el que ja no cal |
| Confidencialitat | Rols, permisos per fila, TLS, disc i còpies xifrats |
| Dret d'accés i de supressió | Saber en quines taules surt una persona (també a les còpies) |
| Responsabilitat proactiva | Auditoria i documentació |

**Pseudonimitzar no és anonimitzar.** Canviar el nom per un número, si algú té la taula de correspondències, continua sent una dada personal.

### Dades per a proves

No copiïs producció a l'aula ni a l'entorn de desenvolupament. Genera-les: és el que fa
[`genera.py`](https://github.com/diegogonzalez48/SQL-Segur/blob/main/exemples/base/genera.py) en aquest curs.

```bash
python3 base/genera.py 42 > altres-dades.sql      # la mateixa llavor dona sempre les mateixes dades
```

## Comprova què has après

??? question "Per què el disparador de PostgreSQL és `SECURITY DEFINER` amb un `search_path` fix?"
    Perquè escrigui a `auditoria` encara que qui fa el canvi no en tingui permís. El `search_path` fix evita que algú li faci executar una
    funció seva amb el mateix nom.

??? question "L'administrador de la base pot esborrar l'auditoria. Com te'n protegeixes?"
    Enviant el registre fora, a un sistema que ell no administra.

## Repte

Fes una vista `empleats_publics` per a una web interna: nom, departament i antiguitat en anys, sense usuari ni sou. Dona'n permís només a
`web`.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE VIEW empleats_publics AS
      SELECT e.nom, d.nom AS departament, extract(year FROM age(e.data_alta))::int AS anys
      FROM empleats e LEFT JOIN departaments d ON d.id = e.departament_id;
    GRANT SELECT ON empleats_publics TO web;
    ```
