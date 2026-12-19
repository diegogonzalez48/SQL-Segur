-- esquema.sql — base de dades de l'empresa fictícia empresa.lab
-- El mateix fitxer funciona a PostgreSQL 18, MariaDB 11.8 i SQLite.
CREATE TABLE departaments (
    id          INTEGER PRIMARY KEY,
    nom         VARCHAR(40)  NOT NULL UNIQUE,
    pressupost  NUMERIC(10,2) NOT NULL CHECK (pressupost >= 0)
);

CREATE TABLE empleats (
    id              INTEGER PRIMARY KEY,
    nom             VARCHAR(60)  NOT NULL,
    usuari          VARCHAR(30)  NOT NULL UNIQUE,
    departament_id  INTEGER,                        -- NULL: encara no en té
    cap_id          INTEGER,                        -- NULL: no té cap per sobre
    sou             NUMERIC(8,2) NOT NULL CHECK (sou > 0),
    data_alta       DATE         NOT NULL,
    FOREIGN KEY (departament_id) REFERENCES departaments (id),
    FOREIGN KEY (cap_id) REFERENCES empleats (id)
);

CREATE TABLE equips (
    id          INTEGER PRIMARY KEY,
    nom         VARCHAR(20) NOT NULL UNIQUE,
    tipus       VARCHAR(20) NOT NULL CHECK (tipus IN ('portatil', 'sobretaula', 'servidor')),
    empleat_id  INTEGER,                            -- NULL: no és de ningú
    FOREIGN KEY (empleat_id) REFERENCES empleats (id)
);

CREATE TABLE tiquets (
    id          INTEGER PRIMARY KEY,
    empleat_id  INTEGER      NOT NULL,
    assumpte    VARCHAR(80)  NOT NULL,
    prioritat   INTEGER      NOT NULL CHECK (prioritat BETWEEN 1 AND 5),
    estat       VARCHAR(10)  NOT NULL CHECK (estat IN ('obert', 'en_curs', 'tancat')),
    creat_el    TIMESTAMP    NOT NULL,
    tancat_el   TIMESTAMP    NULL,
    FOREIGN KEY (empleat_id) REFERENCES empleats (id)
);

CREATE TABLE accessos (
    id         INTEGER PRIMARY KEY,
    usuari     VARCHAR(30) NOT NULL,                -- el que s'ha escrit: pot no existir
    ip         VARCHAR(45) NOT NULL,
    moment     TIMESTAMP   NOT NULL,
    resultat   VARCHAR(5)  NOT NULL CHECK (resultat IN ('ok', 'error'))
);
