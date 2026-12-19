-- prepara.sql — comptes de l'aplicació (PostgreSQL). L'usuari «web_insegur» és propietari de tot, com passa massa sovint.
DROP TABLE IF EXISTS comptes_insegurs, comptes;
CREATE TABLE comptes_insegurs (usuari VARCHAR(30) PRIMARY KEY, clau TEXT NOT NULL);
INSERT INTO comptes_insegurs VALUES ('anna.puig', 'Tardor2026'), ('joan.serra', 'vendes123');
CREATE TABLE comptes (usuari VARCHAR(30) PRIMARY KEY REFERENCES empleats (usuari), sal BYTEA NOT NULL, resum BYTEA NOT NULL);

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'web_insegur') THEN CREATE ROLE web_insegur LOGIN; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'web') THEN CREATE ROLE web LOGIN; END IF;
END $$;
GRANT ALL ON ALL TABLES IN SCHEMA public TO web_insegur;

-- El compte de l'aplicació segura: només el que fa servir.
GRANT SELECT ON comptes TO web;
GRANT SELECT (id, nom, usuari) ON empleats TO web;
GRANT SELECT (id, empleat_id, assumpte, estat) ON tiquets TO web;
ALTER ROLE web SET statement_timeout = '3s';
ALTER ROLE web SET default_transaction_read_only = on;
