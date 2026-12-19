#!/usr/bin/env python3
"""Genera incident.sql: els registres d'una nit a empresa.lab (dades inventades, sempre les mateixes)."""
import datetime as dt
import random

r = random.Random(2026)
USUARIS = ["marta.roca", "anna.puig", "joan.serra", "pere.vila", "nuria.sala", "lluis.gil", "clara.font"]
RUTES = [("/inici", 200, 5_000), ("/tiquets", 200, 12_000), ("/tiquets/nou", 200, 3_000), ("/perfil", 200, 4_000)]
peticions, canvis = [], []


def web(moment, ip, usuari, ruta, codi, mida):
    peticions.append((moment, ip, usuari, ruta, codi, mida))


dia = dt.datetime(2026, 12, 17, 8)
for _ in range(260):                                        # activitat normal, en horari de feina
    u = r.choice(USUARIS)
    ruta, codi, mida = r.choice(RUTES)
    web(dia + dt.timedelta(seconds=r.randrange(9 * 3600)), f"192.168.150.{20 + USUARIS.index(u)}", u, ruta, codi, mida + r.randrange(900))
web(dt.datetime(2026, 12, 17, 12, 4), "192.168.150.25", "lluis.gil", "/entra", 401, 900)
web(dt.datetime(2026, 12, 17, 12, 5), "192.168.150.25", "lluis.gil", "/entra", 200, 1500)

atac, t = "203.0.113.77", dt.datetime(2026, 12, 18, 2, 11, 5)
for u in USUARIS * 3:                                       # proves de contrasenya
    web(t, atac, u, "/entra", 401, 900)
    t += dt.timedelta(seconds=r.randrange(2, 9))
web(t, atac, "pere.vila", "/entra", 200, 1500)
for i in range(6):                                          # mira què hi ha
    t += dt.timedelta(seconds=r.randrange(20, 60))
    web(t, atac, "pere.vila", ["/inici", "/tiquets", "/admin", "/informes", "/informes/nomines", "/api/usuaris"][i], [200, 200, 403, 200, 403, 200][i], 4_000)
t += dt.timedelta(minutes=3)
web(t, atac, "pere.vila", "/tiquets/cerca?q=' UNION SELECT nom, sou FROM empleats --", 200, 48_000)
for i in range(4):                                          # s'ho emporta
    t += dt.timedelta(seconds=40)
    web(t, atac, "pere.vila", f"/informes/exporta?pagina={i + 1}", 200, 9_000_000 + r.randrange(900_000))
t += dt.timedelta(minutes=2)
canvis.append((t, "web", "INSERT", "empleats", "alta de l''usuari suport.extern"))
t += dt.timedelta(seconds=50)
web(t, "203.0.113.78", "suport.extern", "/entra", 200, 1500)
for h in (9, 11, 15):
    canvis.append((dt.datetime(2026, 12, 17, h, 20), "rrhh", "UPDATE", "empleats", "canvi de departament"))

peticions.sort()
canvis.sort()
print("""-- incident.sql — generat per genera_incident.py. Dades inventades; adreces reservades per a documentació.
CREATE TABLE peticions (
    id INTEGER PRIMARY KEY, moment TIMESTAMP NOT NULL, ip VARCHAR(45) NOT NULL, usuari VARCHAR(30) NOT NULL,
    ruta VARCHAR(200) NOT NULL, codi INTEGER NOT NULL, octets INTEGER NOT NULL
);
CREATE TABLE canvis (
    id INTEGER PRIMARY KEY, moment TIMESTAMP NOT NULL, compte_bd VARCHAR(30) NOT NULL, ordre VARCHAR(10) NOT NULL,
    taula VARCHAR(30) NOT NULL, detall VARCHAR(100) NOT NULL
);
INSERT INTO peticions (id, moment, ip, usuari, ruta, codi, octets) VALUES""")
print(",\n".join("    ({}, '{}', '{}', '{}', '{}', {}, {})".format(i, m, ip, u, ru.replace("'", "''"), c, o)
                 for i, (m, ip, u, ru, c, o) in enumerate(peticions, 1)) + ";")
print("INSERT INTO canvis (id, moment, compte_bd, ordre, taula, detall) VALUES")
print(",\n".join(f"    ({i}, '{m}', '{c}', '{o}', '{ta}', '{d}')" for i, (m, c, o, ta, d) in enumerate(canvis, 1)) + ";")
