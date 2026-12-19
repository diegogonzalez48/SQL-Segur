# SQL segur

Aprèn **SQL** de zero fins a administrar una base de dades, amb la **seguretat des de la primera consulta**. Tot s'ha executat
de debò a **PostgreSQL 18** i **MariaDB 11.8 LTS**. CFGS ASIX, perfil professional en ciberseguretat. Curs 2026-27.

!!! abstract "En 1 minut"
    Les dades són el que busca gairebé tothom que ataca una empresa. Aquí aprendràs a fer-hi preguntes, a dissenyar taules que
    no deixin entrar disbarats i a decidir **qui pot veure què**. I quan algú faci un `DELETE` sense `WHERE`, sabràs tornar al
    minut anterior.

## Així comença: entrar sense contrasenya

<div class="demo" data-demo="l08-injeccio"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l08-injeccio.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l08-injeccio.txt"
        ```

## Com funciona cada lliçó

| Bloc | Per a què serveix |
| --- | --- |
| **En 1 minut** | La idea principal |
| **Demo** ▶ | Les ordres gravades, amb una pestanya per a cada motor |
| **🔒 Seguretat** | El que un atacant aprofitaria i com evitar-ho |
| **Errors típics** | Els problemes que es troba tothom |
| **Comprova què has après** i **Reptes** | Preguntes i exercicis amb la solució amagada |

Tot el curs fa servir **una sola base de dades**, la d'`empresa.lab`: empleats, departaments, equips, tiquets i accessos. Les
persones i les dades són inventades.

## Ruta d'aprenentatge

| Bloc | Lliçó | Aprendràs a… | Temps |
| --- | --- | --- | --- |
| 1 · Consultar | [L0 · El laboratori](l00-que-es.md) | Engegar els dos motors i entrar-hi | 45 min |
| | [L1 · Triar](l01-select.md) | `SELECT`, `WHERE`, `ORDER BY` | 60 min |
| | [L2 · NULL](l02-null.md) | No perdre files sense adonar-te'n | 60 min |
| | [L3 · Unir](l03-join.md) | Combinar taules amb `JOIN` | 75 min |
| | [L4 · Agrupar](l04-group.md) | Comptar, sumar i filtrar grups | 60 min |
| | [L5 · Subconsultes](l05-subconsultes.md) | `WITH`, finestres i jerarquies | 75 min |
| 2 · Dissenyar | [L6 · Taules](l06-disseny.md) | Posar les regles a la base de dades | 90 min |
| | [L7 · Transaccions](l07-transaccions.md) | Canviar dades i poder-se'n desdir | 75 min |
| 3 · Ciberseguretat | [L8 · Injecció](l08-injeccio.md) | Entendre-la, i tancar-la de debò | 75 min |
| | [L9 · Rols](l09-rols.md) | Donar només el permís que cal | 60 min |
| | [L10 · Files](l10-files.md) | Que cadascú vegi només el seu | 60 min |
| | [L11 · Connexions](l11-connexions.md) | Xarxa, TLS i contrasenyes | 60 min |
| | [L12 · Auditoria](l12-auditoria.md) | Saber qui ha tocat què, i el RGPD | 60 min |
| 4 · Laboratoris | [Labs 1 a 4](labs/lab1-auditor.md) | Auditor, incident, rescat i porpra | 6 h |
| 5 · Ampliació | [A1 a A4](ampliacio/a1-procediments.md) | Procediments, índexs, còpies i replicació | 8 h |

Unes **20 hores** de curs i **8 més** d'ampliació. Curs curt: L1, L2, L3, L4, L7, L8 i el [lab 4](labs/lab4-porpra.md).

## Què necessites

- Docker i Python 3, en un Linux o una VM ([Docker CE segur](https://diegogonzalez48.github.io/Docker-CE-Segur/)). Amb **8 GB**
  de RAM n'hi ha prou: els dos motors junts en fan servir menys d'1.

## Versions de referència (desembre de 2026)

| Motor | Versió | Suport | Per què |
| --- | --- | --- | --- |
| **PostgreSQL** | 18 (18.7) | Fins al 14/11/2030 | Principal: estricte i amb permisos per fila |
| **MariaDB** | 11.8 LTS | Fins al 4/6/2028 | El de moltes webs i el que porta Ubuntu 26.04 |
| SQLite | 3 | — | Les consultes dels blocs 1 i 2 també hi van |

PostgreSQL 19 va sortir el 19/11/2026; el curs hi passarà quan tingui uns mesos de rodatge.

!!! note "Llicència i autoria"
    Material docent de Diego González (curs 2026-27), amb llicència
    [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). El reproductor de les demos és
    [asciinema-player](https://github.com/asciinema/asciinema-player) (Apache 2.0).
