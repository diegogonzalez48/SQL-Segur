# Lab 2 · Investigar un incident

| Camp | Valor |
| --- | --- |
| **Objectiu** | Reconstruir amb SQL què ha passat una nit: qui ha entrat, què s'ha endut i què ha deixat |
| **Lliçons** | L1–L5 |
| **Durada** | 1 h 30 min |

!!! quote "L'avís"
    Divendres, 8 del matí. El proveïdor d'internet diu que aquesta nit hi ha hagut molta sortida de dades des de la web d'`empresa.lab`. Tens
    dues taules: les peticions a la web (`peticions`) i els canvis a la base de dades (`canvis`).

## 1. Carrega les proves

=== "PostgreSQL"

    ```bash
    cd SQL-Segur/exemples
    docker compose exec -T postgres psql -X -q -U postgres empresa < lab2-incident/incident.sql
    ```

=== "MariaDB"

    ```bash
    cd SQL-Segur/exemples
    docker compose exec -T mariadb sh -c 'mariadb -uroot -p"$(cat /run/secrets/clau_admin)" empresa' < lab2-incident/incident.sql
    ```

| Columna de `peticions` | Significat |
| --- | --- |
| `ruta` | Pàgina. `/entra` és l'inici de sessió |
| `codi` | 200 correcte, 401 contrasenya incorrecta, 403 sense permís |
| `octets` | El que s'ha enviat a qui ho demanava |

## 2. Sis preguntes

1. Quina adreça ha fallat més inicis de sessió, i contra quants usuaris?
2. Ha aconseguit entrar? Amb quin compte i a quina hora?
3. Què ha fet després, pas a pas?
4. Quants MB s'ha endut?
5. Ha deixat alguna porta oberta?
6. Hi ha algun compte que entra i que l'empresa no coneix?

Escriu la consulta i la resposta en una frase. No tanquis cap pregunta sense mirar què hi ha **abans i després** d'aquell moment.

??? tip "Pistes"
    - 2: adreces amb molts 401 que també tenen un 200 a `/entra`.
    - 5: mira `canvis` fora de l'horari de feina.
    - 6: `NOT EXISTS` amb `empleats`.

??? success "Solució"
    ```sql title="exemples/lab2-incident/solucio.sql"
    --8<-- "exemples/lab2-incident/solucio.sql"
    ```

    | Hora | Què ha passat |
    | --- | --- |
    | 02:11 | `203.0.113.77` prova contrasenyes: 21 errors contra 7 usuaris |
    | 02:12:41 | Entra com a `pere.vila` |
    | 02:13–02:16 | Mira què hi ha. `/admin` i `/informes/nomines` el rebutgen |
    | 02:19 | Fa una **injecció SQL** al cercador de tiquets: ja té els sous |
    | 02:19–02:21 | Baixa quatre pàgines d'informes: 38,1 MB |
    | 02:23:55 | Crea l'usuari `suport.extern` |
    | 02:24 | Hi entra des d'una altra adreça: la porta del darrere funciona |

## 3. L'informe

Mig full per a direcció, sense paraules tècniques: què ha passat, quines dades s'han vist, què s'ha de fer **avui** i si cal avisar l'Autoritat de
Protecció de Dades. Recorda el termini de 72 hores.

## Preguntes

1. Bloquejar `203.0.113.77` ho soluciona?
2. Quines tres mesures de les lliçons L8 a L12 haurien aturat o reduït l'atac?
3. Com saps que el registre no l'ha modificat l'atacant?

## Ampliació

- Amb `LAG`, calcula els segons entre petició i petició de l'atacant. És una persona o un programa?
- Escriu una consulta que, cada matí, trobi casos així sense saber-ne l'adreça.
