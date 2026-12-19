-- auditor-postgres.sql — semàfor de seguretat de PostgreSQL 18. NOMÉS LLEGEIX.
-- Executa'l com a administrador, dins de la base que vols revisar:
--   docker compose exec -T postgres psql -X -U postgres empresa < lab1-auditor/auditor-postgres.sql
\pset footer off
WITH parametre AS (
    SELECT name, setting FROM pg_settings
), persones AS (
    SELECT rolname, rolsuper, rolpassword FROM pg_authid WHERE rolcanlogin
), comprovacions (ordre, comprovacio, problema, detall) AS (
    SELECT 1, 'Superusuaris', count(*) > 1, string_agg(rolname, ', ' ORDER BY rolname) FROM persones WHERE rolsuper
    UNION ALL
    SELECT 2, 'Comptes sense contrasenya', count(*) > 0, coalesce(string_agg(rolname, ', '), 'cap') FROM persones WHERE rolpassword IS NULL
    UNION ALL
    SELECT 3, 'Contrasenyes MD5 (antigues)', count(*) > 0, coalesce(string_agg(rolname, ', '), 'cap') FROM persones WHERE rolpassword LIKE 'md5%'
    UNION ALL
    SELECT 4, 'Xifratge de contrasenyes', setting <> 'scram-sha-256', setting FROM parametre WHERE name = 'password_encryption'
    UNION ALL
    SELECT 5, 'Entrada sense contrasenya (trust)', count(*) > 0, count(*) || ' regles a pg_hba.conf, ' || count(*) FILTER (WHERE type <> 'local') || ' per xarxa'
      FROM pg_hba_file_rules WHERE auth_method = 'trust'
    UNION ALL
    SELECT 6, 'Entrada des de qualsevol adreça', count(*) > 0, count(*) || ' regles' FROM pg_hba_file_rules WHERE address IN ('all', '0.0.0.0', '::') OR address LIKE '%/0'
    UNION ALL
    SELECT 7, 'TLS', setting <> 'on', setting FROM parametre WHERE name = 'ssl'
    UNION ALL
    SELECT 8, 'Permisos per a tothom (PUBLIC)', count(*) > 0, coalesce(string_agg(DISTINCT table_name || ' (' || privilege_type || ')', ', '), 'cap')
      FROM information_schema.table_privileges WHERE grantee = 'PUBLIC' AND table_schema NOT IN ('pg_catalog', 'information_schema')
    UNION ALL
    SELECT 9, 'Funcions SECURITY DEFINER sense search_path', count(*) > 0, coalesce(string_agg(p.oid::regprocedure::text, ', '), 'cap')
      FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
      WHERE p.prosecdef AND n.nspname NOT IN ('pg_catalog', 'information_schema')
        AND NOT EXISTS (SELECT 1 FROM unnest(p.proconfig) c WHERE c LIKE 'search_path=%')
    UNION ALL
    SELECT 10, 'Registre de connexions', setting IN ('', 'off'), CASE WHEN setting = '' THEN 'desactivat' ELSE setting END FROM parametre WHERE name = 'log_connections'
    UNION ALL
    SELECT 11, 'Registre d''ordres', setting = 'none', setting FROM parametre WHERE name = 'log_statement'
)
SELECT CASE WHEN problema THEN 'AVIS' ELSE 'OK' END AS estat, comprovacio, detall FROM comprovacions ORDER BY ordre;
