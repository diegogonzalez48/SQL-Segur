#!/usr/bin/env python3
"""Genera unes altres dades per a la mateixa base, a partir d'una llavor.

Ús: python3 genera.py LLAVOR > altres-dades.sql

La mateixa llavor dona sempre les mateixes dades. Serveix per comprovar que una consulta és correcta
de debò i no només amb les dades d'exemple. Per a un examen, la llavor no s'ha de publicar.
Les dades porten expressament els casos que fan caure consultes mal fetes: NULL, empats, un
departament sense empleats, un empleat sense tiquets i un nom amb apòstrof.
"""
import datetime as dt
import random
import sys

NOMS = "Laia Pau Jana Nil Ona Marc Fatou Biel Irene Omar Júlia Arnau Wei Carla Hugo Mireia".split()
COGNOMS = ["Riba", "Soler", "O'Connor", "Camps", "Diallo", "Vidal", "Pons", "Haddad", "Bosch", "Chen", "Ferrer", "Rius"]
DEPARTAMENTS = ["Compres", "Finances", "Logística", "Màrqueting", "Qualitat", "Sistemes"]
ASSUMPTES = ["Pantalla negra", "No va el Wi-Fi", "Alta d'usuari", "Disc ple", "Correu sospitós", "Canvi de tòner"]


def valor(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def insereix(taula, columnes, files):
    cos = ",\n".join("    (" + ", ".join(valor(v) for v in fila) + ")" for fila in files)
    print(f"INSERT INTO {taula} ({columnes}) VALUES\n{cos};\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = random.Random(sys.argv[1])
    deps = [(i, n, r.randrange(10, 90) * 1000) for i, n in enumerate(r.sample(DEPARTAMENTS, 5), 1)]
    insereix("departaments", "id, nom, pressupost", deps)

    empleats, n = [], r.randrange(11, 15)
    noms = r.sample(NOMS, n)
    sous = [r.randrange(30, 60) * 50 for _ in range(n)]
    sous[3] = sous[4] = max(sous) + 50          # empat al sou més alt
    for i in range(1, n + 1):
        cognom = "O'Connor" if i == 2 else r.choice(COGNOMS)
        usuari = f"{noms[i - 1]}.{cognom}".lower().replace("'", "").replace("ú", "u")
        dep = None if i in (n, n - 1) else r.randrange(1, 5)     # el departament 5 queda sense ningú
        cap = None if i == 1 else r.randrange(1, i)
        alta = dt.date(2016, 1, 1) + dt.timedelta(days=r.randrange(3900))
        empleats.append((i, f"{noms[i - 1]} {cognom}", usuari, dep, cap, sous[i - 1], alta))
    insereix("empleats", "id, nom, usuari, departament_id, cap_id, sou, data_alta", empleats)

    equips = [(i, f"EQ-{i:03}", r.choice(["portatil", "sobretaula"]), r.randrange(1, n)) for i in range(1, 8)]
    insereix("equips", "id, nom, tipus, empleat_id", equips + [(8, "SRV-01", "servidor", None)])

    tiquets = []
    for i in range(1, r.randrange(14, 22)):
        creat = dt.datetime(2026, 10, 1, 8) + dt.timedelta(minutes=r.randrange(100_000))
        estat = r.choice(["obert", "en_curs", "tancat", "tancat"])
        tancat = creat + dt.timedelta(minutes=r.randrange(10, 5000)) if estat == "tancat" else None
        tiquets.append((i, r.randrange(1, n), r.choice(ASSUMPTES), r.randrange(1, 6), estat, creat, tancat))
    insereix("tiquets", "id, empleat_id, assumpte, prioritat, estat, creat_el, tancat_el", tiquets)

    accessos, moment = [], dt.datetime(2026, 12, 18, 8)
    for i in range(1, 41):
        moment += dt.timedelta(seconds=r.randrange(5, 900))
        dolent = r.random() < 0.5
        ip = r.choice(["203.0.113.9", "198.51.100.44"]) if dolent else f"192.168.150.{r.randrange(20, 30)}"
        usuari = r.choice([e[2] for e in empleats] + ["admin", "root"])
        accessos.append((i, usuari, ip, moment, "error" if dolent and r.random() < 0.9 else "ok"))
    insereix("accessos", "id, usuari, ip, moment, resultat", accessos)


if __name__ == "__main__":
    main()
