# B · SQL Server i sinònims

Si l'empresa té Windows Server, és probable que t'hi trobis **SQL Server**. El que has après hi serveix; canvien aquests detalls.

!!! warning "Aquest annex no s'ha executat"
    A diferència de la resta del curs, els exemples d'aquesta pàgina surten de la documentació oficial i no passen les proves automàtiques.

| | PostgreSQL | SQL Server (T-SQL) |
| --- | --- | --- |
| Els 10 primers | `LIMIT 10` | `SELECT TOP (10) …` |
| Pàgines | `LIMIT 10 OFFSET 20` | `ORDER BY … OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY` |
| Ajuntar textos | `||` | `+` o `CONCAT` |
| Número automàtic | `GENERATED … AS IDENTITY` | `IDENTITY(1,1)` |
| Ara | `now()` | `SYSDATETIME()` |
| Noms amb espais | `"el nom"` | `[el nom]` |
| Variable | `n` dins de PL/pgSQL | `@n` |
| Consola | `psql` | `sqlcmd` |
| Usuaris | Rols | *Login* (servidor) i *user* (base de dades) |

## Sinònims

Un **sinònim** és un altre nom per a una taula o vista. El currículum de 0377 en parla (criteri 3.2). Existeixen a SQL Server i a Oracle;
PostgreSQL no en té.

```sql title="SQL Server"
CREATE SYNONYM dbo.treballadors FOR rrhh.dbo.empleats;
SELECT nom FROM dbo.treballadors;
DROP SYNONYM dbo.treballadors;
```

Per obtenir el mateix efecte a PostgreSQL i a MariaDB, una **vista**:

```sql
CREATE VIEW treballadors AS SELECT * FROM empleats;
```

A PostgreSQL, a més, el `search_path` permet escriure el nom d'una taula sense dir-ne l'esquema: `ALTER ROLE web SET search_path = botiga;`

## Seguretat: el que has de mirar primer

- Autenticació de **Windows** (Kerberos) i no contrasenyes de SQL Server. El compte `sa`, desactivat.
- El servei, amb una **gMSA** i sense ser administrador del servidor.
- `xp_cmdshell` desactivat: executa ordres de Windows.
- Permisos per fila: n'hi ha, amb `CREATE SECURITY POLICY`.
- Des de PowerShell, consultes amb paràmetres ([PowerShell segur, L8](https://diegogonzalez48.github.io/PowerShell-Segur/l08-injeccio/)).

Edicions per aprendre, gratuïtes: *Express* (amb límits de mida) i *Developer* (completa, però no per a producció).
