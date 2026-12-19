-- solucio.sql — una solució del laboratori 2. Funciona als tres motors (PostgreSQL, MariaDB i SQLite).

-- 1. Quina adreça ha fallat més? (i contra quants usuaris)
SELECT ip, COUNT(*) AS fallades, COUNT(DISTINCT usuari) AS usuaris
FROM peticions WHERE ruta = '/entra' AND codi = 401
GROUP BY ip ORDER BY fallades DESC;

-- 2. Ha entrat? Amb quin compte i a quina hora?
SELECT usuari, moment FROM peticions
WHERE ruta = '/entra' AND codi = 200
  AND ip IN (SELECT ip FROM peticions WHERE ruta = '/entra' AND codi = 401 GROUP BY ip HAVING COUNT(*) >= 5);

-- 3. Què ha fet després, en ordre?
SELECT moment, ruta, codi, octets FROM peticions
WHERE ip = '203.0.113.77' AND codi <> 401 ORDER BY moment;

-- 4. Quants MB s'ha emportat?
SELECT ROUND(SUM(octets) / 1000000.0, 1) AS mb FROM peticions WHERE ip = '203.0.113.77' AND ruta LIKE '/informes/exporta%';

-- 5. Ha deixat una porta oberta? Canvis fora de l'horari de feina
SELECT moment, compte_bd, ordre, detall FROM canvis WHERE moment >= '2026-12-17 20:00:00' ORDER BY moment;

-- 6. Comptes que entren i que l'empresa no coneix
SELECT DISTINCT p.usuari, p.ip FROM peticions p
WHERE p.codi = 200 AND NOT EXISTS (SELECT 1 FROM empleats e WHERE e.usuari = p.usuari);
