# L11 · Connexions i contrasenyes

!!! abstract "En 1 minut"
    Una base de dades **no s'ha de veure des d'internet**, ni des de la xarxa d'usuaris. Només hi arriben els servidors que la
    necessiten, amb **TLS** i amb un compte que té una contrasenya llarga o un certificat.

## Demo

<div class="demo" data-demo="l11-connexions"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/l11-connexions.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/l11-connexions.txt"
        ```

## Les quatre portes

| Porta | PostgreSQL | MariaDB |
| --- | --- | --- |
| 1. On escolta | `listen_addresses = '10.10.10.31'` | `bind-address = 10.10.10.31` |
| 2. Tallafocs | Port 5432, només des de l'aplicació | Port 3306, igual |
| 3. Qui i des d'on | `pg_hba.conf` | `'web'@'10.10.10.21'` |
| 4. Amb què | `scram-sha-256` o certificat | `ed25519` o certificat |

```text title="pg_hba.conf: es llegeix de dalt a baix i mana la primera línia que coincideix"
# tipus    base     usuari     adreça            mètode
local      all      postgres                     peer
hostssl    empresa  web        10.10.10.21/32    scram-sha-256
hostssl    empresa  +informes  10.10.20.0/24     scram-sha-256
host       all      all        all               reject
```

`hostssl` només accepta connexions xifrades. `trust` vol dir **sense contrasenya**: no en deixis cap.

## TLS: no n'hi ha prou amb xifrar

| Al client | Protegeix de qui escolta | I de qui es fa passar pel servidor |
| --- | --- | --- |
| `sslmode=prefer` (per defecte) | No segur: pot acabar sense xifrar | No |
| `sslmode=require` | Sí | No |
| **`sslmode=verify-full`** amb la CA | Sí | Sí |

A MariaDB, des de l'11.4, el client ja comprova el certificat per defecte. Demana'l al compte amb `REQUIRE SSL`.

## La contrasenya de l'aplicació

| On | Veredicte |
| --- | --- |
| Al codi o al repositori | ❌ |
| `mariadb -pSecret` | ❌ Surt a la llista de processos i a l'historial |
| `~/.pgpass` o `~/.my.cnf` amb permisos 600 | ✅ Per a persones i guions |
| Secret de Docker o credencial de systemd | ✅ Per a serveis |
| Certificat de client, o Kerberos al domini | ✅✅ No hi ha contrasenya |

!!! danger "🔒 Seguretat: les contrasenyes dels **teus** usuaris"
    Les que es desen en una taula de l'aplicació van amb una funció **lenta i amb sal**: Argon2id, scrypt o bcrypt. Mai MD5, SHA-256 sol, ni
    xifrades «per poder-les recuperar». El [lab 4](labs/lab4-porpra.md) ho fa amb `hashlib.scrypt`, que ja ve amb Python.

    I no calculis el resum dins del SQL (`WHERE clau = MD5('…')`): la contrasenya quedaria escrita als registres.

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `no pg_hba.conf entry for host` | Cap línia coincideix | Afegir-la i `SELECT pg_reload_conf();` |
| `Peer authentication failed` | Connexió local amb un altre usuari de Linux | `-h 127.0.0.1`, o `sudo -u postgres` |
| `Access denied for user 'web'@'10.0.0.5'` | El compte és per a una altra adreça | `SELECT user, host FROM mysql.user;` |

## Comprova què has après

??? question "Per què `sslmode=require` no és suficient en una xarxa hostil?"
    Xifra, però no comprova amb qui parla. Algú al mig pot presentar el seu propi certificat.

## Repte

Al laboratori, mira si el port de PostgreSQL es veu des d'un altre equip de l'aula. Després treu el `127.0.0.1:` del `compose.yaml`, torna-ho a
mirar i **deixa-ho com estava**.

??? success "Solució"
    `nc -zv IP_DEL_TEU_EQUIP 5432` des de l'altre equip: primer rebutja i després connecta. Només contra el teu equip.
