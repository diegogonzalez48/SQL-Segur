# A · Full de referència

## L'ordre d'una consulta

```sql
WITH …
SELECT DISTINCT columnes, COUNT(*)
FROM a JOIN b ON … LEFT JOIN c ON …
WHERE files  GROUP BY columnes  HAVING grups
ORDER BY … DESC  LIMIT 10 OFFSET 20;
```

## Un motor i l'altre

| | PostgreSQL 18 | MariaDB 11.8 | SQLite 3 |
| --- | --- | --- | --- |
| Ajuntar textos | `||` o `CONCAT` | `CONCAT` | `||` |
| Número automàtic | `GENERATED ALWAYS AS IDENTITY` | `AUTO_INCREMENT` | `INTEGER PRIMARY KEY` |
| Sense majúscules | `ILIKE` | `LIKE` | `LIKE` (només ASCII) |
| Ara | `now()` | `NOW()` | `datetime('now')` |
| Dies entre dates | `d2 - d1` | `DATEDIFF(d2, d1)` | `julianday(d2) - julianday(d1)` |
| Inserir o actualitzar | `ON CONFLICT … DO UPDATE` | `ON DUPLICATE KEY UPDATE` | `ON CONFLICT … DO UPDATE` |
| Tornar el que s'ha tocat | `RETURNING` | `RETURNING` (no a `UPDATE`) | `RETURNING` |
| Noms amb espais | `"el nom"` | `` `el nom` `` | `"el nom"` |
| `FULL JOIN` | Sí | No: `LEFT` + `UNION` + `RIGHT` | Sí |
| Permisos i rols | Sí | Sí | No en té |
| Permisos per fila | Sí | No | No |
| DDL dins d'una transacció | Sí | No | Sí |
| `GROUP BY` estricte | Sí | Només amb `ONLY_FULL_GROUP_BY` | No |

## Segur o insegur

| ❌ | ✅ |
| --- | --- |
| `f"… = '{x}'"` | `execute("… = %s", (x,))` |
| L'aplicació és `root` o `postgres` | Un compte amb el mínim |
| `SELECT *` a l'aplicació | Columnes escrites |
| `DELETE` directe | `BEGIN`, `SELECT`, `DELETE`, mirar, `COMMIT` |
| `x = NULL`, `NOT IN (subconsulta)` | `IS NULL`, `NOT EXISTS` |
| `FLOAT` per a diners | `NUMERIC` |
| `MD5(clau)` | Argon2id, scrypt o bcrypt, a l'aplicació |
| `trust`, `'web'@'%'` | `scram-sha-256` i adreça concreta |
| `sslmode=require` | `sslmode=verify-full` |
| Còpia que ningú ha provat | Restauració cronometrada cada mes |
