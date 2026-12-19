-- dades.sql — dades inventades. Les adreces són de rangs reservats per a documentació.
INSERT INTO departaments (id, nom, pressupost) VALUES
    (1, 'Direcció', 90000), (2, 'Sistemes', 60000), (3, 'Vendes', 45000), (4, 'Suport', 30000), (5, 'Recerca', 20000);

INSERT INTO empleats (id, nom, usuari, departament_id, cap_id, sou, data_alta) VALUES
    (1,  'Marta Roca',    'marta.roca',  1,    NULL, 4200, '2015-03-01'),
    (2,  'Anna Puig',     'anna.puig',   2,    1,    3100, '2017-09-15'),
    (3,  'Joan Serra',    'joan.serra',  3,    1,    2900, '2018-01-10'),
    (4,  'Pere Vila',     'pere.vila',   4,    2,    2100, '2019-06-03'),
    (5,  'Núria Sala',    'nuria.sala',  2,    2,    2600, '2020-02-17'),
    (6,  'Lluís Gil',     'lluis.gil',   3,    3,    2000, '2021-11-02'),
    (7,  'Aisha Benali',  'aisha.benali', 2,   2,    2600, '2022-04-25'),
    (8,  'Oriol Mas',     'oriol.mas',   4,    4,    1750, '2023-09-11'),
    (9,  'Clara Font',    'clara.font',  3,    3,    2000, '2024-01-08'),
    (10, 'Iker Soto',     'iker.soto',   NULL, 1,    1500, '2026-10-01');

INSERT INTO equips (id, nom, tipus, empleat_id) VALUES
    (1, 'PT-001', 'portatil', 1), (2, 'PT-002', 'portatil', 2), (3, 'PT-003', 'portatil', 3), (4, 'SB-004', 'sobretaula', 4),
    (5, 'SB-005', 'sobretaula', 5), (6, 'PT-006', 'portatil', 2), (7, 'SRV-DC01', 'servidor', NULL), (8, 'SRV-BD01', 'servidor', NULL);

INSERT INTO tiquets (id, empleat_id, assumpte, prioritat, estat, creat_el, tancat_el) VALUES
    (1,  3, 'No va la impressora',           3, 'tancat',  '2026-11-02 09:10:00', '2026-11-02 11:40:00'),
    (2,  6, 'Contrasenya caducada',          2, 'tancat',  '2026-11-03 08:05:00', '2026-11-03 08:20:00'),
    (3,  9, 'El portàtil no arrenca',        5, 'tancat',  '2026-11-09 10:00:00', '2026-11-11 10:00:00'),
    (4,  3, 'Correu sospitós amb adjunt',    5, 'tancat',  '2026-11-16 12:30:00', '2026-11-16 12:55:00'),
    (5,  1, 'Accés a la carpeta de vendes',  3, 'en_curs', '2026-12-01 09:00:00', NULL),
    (6,  8, 'Ratolí nou',                    1, 'obert',   '2026-12-02 15:45:00', NULL),
    (7,  6, 'La VPN es talla',               4, 'en_curs', '2026-12-10 18:20:00', NULL),
    (8,  4, 'Actualitzar el programa de TPV', 2, 'obert',  '2026-12-14 10:10:00', NULL),
    (9,  3, 'No puc entrar a l''ERP',        4, 'obert',   '2026-12-17 08:02:00', NULL);

INSERT INTO accessos (id, usuari, ip, moment, resultat) VALUES
    (1,  'anna.puig',     '192.168.150.21', '2026-12-18 08:01:10', 'ok'),
    (2,  'joan.serra',    '192.168.150.33', '2026-12-18 08:03:42', 'error'),
    (3,  'joan.serra',    '192.168.150.33', '2026-12-18 08:03:55', 'ok'),
    (4,  'administrador', '203.0.113.50',   '2026-12-18 23:10:01', 'error'),
    (5,  'admin',         '203.0.113.50',   '2026-12-18 23:10:04', 'error'),
    (6,  'root',          '203.0.113.50',   '2026-12-18 23:10:07', 'error'),
    (7,  'anna.puig',     '203.0.113.50',   '2026-12-18 23:10:12', 'error'),
    (8,  'joan.serra',    '203.0.113.50',   '2026-12-18 23:10:15', 'error'),
    (9,  'joan.serra',    '203.0.113.50',   '2026-12-18 23:10:19', 'error'),
    (10, 'joan.serra',    '203.0.113.50',   '2026-12-18 23:10:26', 'ok'),
    (11, 'clara.font',    '198.51.100.7',   '2026-12-19 07:55:00', 'error'),
    (12, 'clara.font',    '198.51.100.7',   '2026-12-19 07:55:30', 'ok');
