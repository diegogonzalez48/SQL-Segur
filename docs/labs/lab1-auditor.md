# Lab 1 · Auditor del servidor

| Camp | Valor |
| --- | --- |
| **Objectiu** | Trobar, només amb consultes, els errors de configuració d'un PostgreSQL i d'un MariaDB |
| **Lliçons** | L3, L4, L9 i L11 |
| **Durada** | 1 h 15 min |

## 1. La configuració també són taules

Cada motor guarda els usuaris, els permisos i els paràmetres en taules pròpies: el **diccionari de dades**.

| Què | PostgreSQL | MariaDB |
| --- | --- | --- |
| Taules i columnes | `information_schema.columns` | `information_schema.columns` |
| Usuaris i rols | `pg_roles`, `pg_authid` | `mysql.global_priv`, `mysql.user` |
| Paràmetres | `pg_settings` | `SHOW VARIABLES`, `@@nom` |
| Qui pot entrar | `pg_hba_file_rules` | Columna `host` de cada compte |

Abans de mirar la solució, escriu tu dues consultes: els comptes que són administradors, i els que no tenen contrasenya.

## 2. Executa els auditors

```bash
cd SQL-Segur/exemples
docker compose exec -T postgres psql -X -U postgres empresa < lab1-auditor/auditor-postgres.sql
docker compose exec -T mariadb sh -c 'mariadb -t -uroot -p"$(cat /run/secrets/clau_admin)"' < lab1-auditor/auditor-mariadb.sql
```

```text
| AVIS  | Entrada sense contrasenya (trust)           | … regles a pg_hba.conf, … per xarxa
| AVIS  | TLS                                         | off
| AVIS  | LOCAL INFILE                                | activat
| AVIS  | Registre binari (per recuperar dades)       | desactivat
```

Els avisos són **de debò**: les imatges oficials estan pensades per ser còmodes, no per posar-les tal qual en producció.

## 3. Entén cada avís i arregla'n quatre

| Avís | Què pot passar | Com s'arregla |
| --- | --- | --- |
| `trust` | Qui entra al contenidor és administrador | `POSTGRES_INITDB_ARGS: --auth-local=scram-sha-256` (en crear la base) |
| TLS `off` | Les dades viatgen llegibles | Certificat, `ssl = on` i `hostssl` |
| `LOCAL INFILE` | Un servidor fals pot demanar fitxers al client | `--local-infile=0` |
| `secure_file_priv` buit | Amb `FILE`, es pot escriure a tot arreu | `--secure-file-priv=/var/lib/mysql-files` |
| Registre binari | No es pot tornar al minut anterior | `--log-bin` |

Posa'ls a la línia `command:` del teu `compose.yaml`, recrea els contenidors i torna a passar l'auditor.

## 4. Els guions

??? example "PostgreSQL"
    ```sql title="exemples/lab1-auditor/auditor-postgres.sql"
    --8<-- "exemples/lab1-auditor/auditor-postgres.sql"
    ```

??? example "MariaDB"
    ```sql title="exemples/lab1-auditor/auditor-mariadb.sql"
    --8<-- "exemples/lab1-auditor/auditor-mariadb.sql"
    ```

## Preguntes

1. Què és una funció `SECURITY DEFINER` sense `search_path`, i per què és perillosa?
2. L'auditor necessita ser administrador. Quin risc té, i com el reduiries?
3. Per què `%` com a adreça d'un compte de MariaDB és un avís encara que hi hagi tallafocs?

## Ampliació

- Afegeix una comprovació: usuaris que són **propietaris** de taules i no haurien de ser-ho.
- Desa'n els resultats cada nit i avisa només quan alguna cosa canviï.
