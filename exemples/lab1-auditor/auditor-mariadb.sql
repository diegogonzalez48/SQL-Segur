-- auditor-mariadb.sql — semàfor de seguretat de MariaDB 11.8. NOMÉS LLEGEIX.
--   docker compose exec -T mariadb sh -c 'mariadb -t -uroot -p"$(cat /run/secrets/clau_admin)"' < lab1-auditor/auditor-mariadb.sql
WITH comptes AS (
    SELECT CONCAT(user, '@', host) AS compte, user, host, JSON_VALUE(priv, '$.plugin') AS plugin,
           COALESCE(JSON_VALUE(priv, '$.authentication_string'), '') AS resum,
           COALESCE(JSON_VALUE(priv, '$.account_locked'), 'false') IN ('true', '1') AS bloquejat,
           COALESCE(JSON_VALUE(priv, '$.ssl_type'), 0) AS tls
    FROM mysql.global_priv WHERE COALESCE(JSON_VALUE(priv, '$.is_role'), 'false') NOT IN ('true', '1') AND user <> 'PUBLIC'
), comprovacions (ordre, comprovacio, problema, detall) AS (
    SELECT 1, 'Comptes anònims', COUNT(*) > 0, COUNT(*) FROM comptes WHERE user = ''
    UNION ALL
    SELECT 2, 'root des de la xarxa', COUNT(*) > 0, COALESCE(GROUP_CONCAT(compte), 'no') FROM comptes
      WHERE user = 'root' AND host NOT IN ('localhost', '127.0.0.1', '::1')
    UNION ALL
    SELECT 3, 'Comptes sense contrasenya', COUNT(*) > 0, COALESCE(GROUP_CONCAT(compte), 'cap') FROM comptes
      WHERE resum = '' AND plugin IN ('mysql_native_password', 'ed25519', 'parsec') AND NOT bloquejat
    UNION ALL
    SELECT 4, 'Comptes des de qualsevol adreça', COUNT(*) > 0, COALESCE(GROUP_CONCAT(compte), 'cap') FROM comptes WHERE host = '%'
    UNION ALL
    SELECT 5, 'Comptes de xarxa sense TLS obligatori', COUNT(*) > 0, COALESCE(GROUP_CONCAT(compte), 'cap') FROM comptes
      WHERE host NOT IN ('localhost', '127.0.0.1', '::1') AND tls = 0
    UNION ALL
    SELECT 6, 'Permís FILE (llegir fitxers del servidor)', COUNT(*) > 0, COALESCE(GROUP_CONCAT(DISTINCT grantee), 'només root') FROM information_schema.user_privileges
      WHERE privilege_type = 'FILE' AND grantee NOT LIKE '\'root\'@%' AND grantee NOT LIKE '\'mysql\'@%'
    UNION ALL
    SELECT 7, 'LOCAL INFILE', @@local_infile = 1, IF(@@local_infile = 1, 'activat', 'desactivat')
    UNION ALL
    SELECT 8, 'secure_file_priv', COALESCE(@@secure_file_priv, '') = '', IF(COALESCE(@@secure_file_priv, '') = '', 'sense límit', @@secure_file_priv)
    UNION ALL
    SELECT 9, 'Base de dades de prova', COUNT(*) > 0, IF(COUNT(*) > 0, 'existeix', 'no') FROM information_schema.schemata WHERE schema_name = 'test'
    UNION ALL
    SELECT 10, 'Registre binari (per recuperar dades)', @@log_bin = 0, IF(@@log_bin = 1, 'activat', 'desactivat')
)
SELECT IF(problema, 'AVIS', 'OK') AS estat, comprovacio, detall FROM comprovacions ORDER BY ordre;
