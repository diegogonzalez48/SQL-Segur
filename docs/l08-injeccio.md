# L8 · Injecció SQL

!!! abstract "En 1 minut"
    Si una aplicació munta la consulta **enganxant** el que escriu l'usuari, l'usuari pot escriure SQL. Amb una cometa n'hi ha prou
    per entrar sense contrasenya o endur-se una taula. La solució té més de vint anys i és senzilla: **paràmetres**. La dada viatja a
    part i mai no s'interpreta.

## Demo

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

## Per què funciona

```python
sql = f"SELECT … WHERE usuari = '{usuari}'"                     # ❌ text i dada, barrejats
bd.execute("SELECT … WHERE usuari = %s", (usuari,))             # ✅ la dada va a part
```

| Llenguatge | Amb paràmetres |
| --- | --- |
| Python (psycopg, PyMySQL) | `cur.execute("… WHERE usuari = %s", (usuari,))` |
| PHP (PDO) | `$q = $bd->prepare('… WHERE usuari = ?'); $q->execute([$usuari]);` |
| Java | `PreparedStatement` i `setString(1, usuari)` |
| C# | `cmd.Parameters.Add("@usuari", SqlDbType.VarChar).Value = usuari;` |
| Bash (psql) | `psql -v u="$usuari" <<< "SELECT … WHERE usuari = :'u'"` |

Compte: a Python, `execute("… %s" % usuari)` torna a ser enganxar. Ha de ser una **coma**, no un `%`.

## Els tipus d'atac

| Tipus | Què veu l'atacant |
| --- | --- |
| **UNION** | Les dades, dins de la mateixa pàgina |
| **Per errors** | El missatge d'error porta la dada |
| **Cega, sí o no** | La pàgina canvia si la condició és certa: lletra a lletra |
| **Cega, per temps** | La resposta triga si és certa |
| **De segon ordre** | La dada es desa bé i es fa servir malament més tard |

## El que no pot ser un paràmetre

Els **noms** de taula o columna i `ASC`/`DESC` no admeten paràmetres. Es trien d'una llista:

```python
ORDRES = {"nom": "nom", "data": "data_alta"}
ordre = ORDRES.get(demanat, "nom")
```

## Defensa en capes

1. **Paràmetres** a totes les consultes. Això l'elimina.
2. **Mínim privilegi**: si tot i així passa, que el compte de l'aplicació no pugui llegir `sou` ni escriure ([L9](l09-rols.md)).
3. **Errors discrets**: el detall, al registre; a l'usuari, «hi ha hagut un problema».
4. **Tallafocs d'aplicacions** i registre, per detectar-ho. No per confiar-hi.

!!! danger "🔒 Seguretat: els pedaços que no serveixen"
    - **Duplicar cometes a mà**: no protegeix on no n'hi ha, com a `WHERE id = 5`.
    - **Prohibir `SELECT` o `UNION`**: es pot escriure de mil maneres, i un client que es digui *Union* no podrà comprar.
    - **Validar al navegador**: qui ataca no fa servir el teu formulari.
    - **Un procediment emmagatzemat** que per dins enganxa text té el mateix problema.

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `O'Connor` fa petar el formulari | Hi ha injecció! | Paràmetres. És la prova més innocent |
| `IN (%s)` amb una llista no funciona | Un paràmetre és un valor | PostgreSQL: `= ANY(%s)`. MariaDB: un `%s` per element |

## Comprova què has après

??? question "Amb paràmetres, què passa si algú escriu `' OR '1'='1`?"
    Es busca un usuari que es digui exactament així. No n'hi ha cap.

??? question "Un ORM t'estalvia el problema?"
    En la majoria de casos, perquè fa servir paràmetres. Però gairebé tots deixen escriure SQL a mà, i allà torna.

## Repte

Arregla aquesta funció, i digues què passaria amb `id=0 OR TRUE`:

```python
def esborra(d):
    bd.execute(f"DELETE FROM tiquets WHERE id = {d['id']}")
```

??? success "Solució"
    Esborraria **tots** els tiquets. `bd.execute("DELETE FROM tiquets WHERE id = %s", (int(d["id"]),))`, i comprovar abans que el
    tiquet és de qui ho demana: els paràmetres eviten la injecció, no la falta de permisos.
