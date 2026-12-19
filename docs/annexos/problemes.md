# C · Resolució de problemes

| Problema | Causa probable | Què fer |
| --- | --- | --- |
| `port is already allocated` | Ja tens un PostgreSQL o MariaDB a l'equip | Canvia el primer número: `127.0.0.1:15432:5432` |
| `permission denied … docker.sock` | El teu usuari no pot fer servir Docker | [Docker CE segur, L1](https://diegogonzalez48.github.io/Docker-CE-Segur/) |
| «No puc preparar PostgreSQL» | Els contenidors no estan engegats | `./prepara.sh` |
| `password authentication failed` després de canviar `clau_admin.txt` | La clau només es llegeix el **primer** cop | `docker compose down -v` i `./prepara.sh` |
| `relation "empleats" does not exist` | Ets en una altra base | `\c empresa` |
| psql es queda amb `empresa-#` | Falta el `;` | Escriu-lo, o `\r` per descartar |
| `current transaction is aborted` | Una ordre de la transacció ha fallat | `ROLLBACK;` |
| Els accents surten malament | Codificació de la terminal | `\encoding UTF8`; a MariaDB, `SET NAMES utf8mb4` |
| `database files are incompatible with server` | Volum d'una altra versió major | `pg_dump` amb la versió vella i restaurar a la nova |
| El lab 3 diu «Moment no vàlid» | Falta la zona horària | `2026-12-19 11:42:07+01` |
| MariaDB troba «anna» quan busques «ANNA» | Comparació sense majúscules ni accents | `WHERE nom = BINARY 'ANNA'` o una col·lació `_bin` |
