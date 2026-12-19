#!/usr/bin/env python3
"""prova-sqlite.py — l'esquema, les dades, el generador i les solucions funcionen també a SQLite (el motor de CodeRunner)."""
import pathlib
import sqlite3
import subprocess
import sys

EX = pathlib.Path(__file__).resolve().parent.parent / "exemples"


def base(dades):
    bd = sqlite3.connect(":memory:")
    bd.execute("PRAGMA foreign_keys = ON")
    bd.executescript((EX / "base/esquema.sql").read_text(encoding="utf-8") + dades)
    return bd


bd = base((EX / "base/dades.sql").read_text(encoding="utf-8") + (EX / "lab2-incident/incident.sql").read_text(encoding="utf-8"))
resultats = [bd.execute(q).fetchall() for q in (EX / "lab2-incident/solucio.sql").read_text(encoding="utf-8").split(";") if q.strip()]
assert resultats[0][0] == ("203.0.113.77", 21, 7), resultats[0]
assert resultats[1] == [("pere.vila", "2026-12-18 02:12:41")], resultats[1]
assert resultats[3] == [(38.1,)], resultats[3]
assert resultats[5] == [("suport.extern", "203.0.113.78")], resultats[5]

for llavor in [str(i) for i in range(60)] + ["examen"]:
    sql = [subprocess.run([sys.executable, EX / "base/genera.py", llavor], capture_output=True, text=True, encoding="utf-8", check=True).stdout for _ in range(2)]
    assert sql[0] == sql[1], "la mateixa llavor ha de donar les mateixes dades"
    g = base(sql[0])
    un = lambda q: g.execute(q).fetchone()[0]
    assert un("SELECT COUNT(*) FROM empleats WHERE departament_id IS NULL") == 2
    assert un("SELECT COUNT(*) FROM empleats WHERE sou = (SELECT MAX(sou) FROM empleats)") == 2, llavor
    assert un("SELECT COUNT(*) FROM departaments d LEFT JOIN empleats e ON e.departament_id = d.id WHERE e.id IS NULL") >= 1
    assert un("SELECT COUNT(*) FROM empleats WHERE id NOT IN (SELECT empleat_id FROM tiquets)") >= 1
    assert un("SELECT COUNT(*) FROM empleats WHERE nom LIKE '%''%'") >= 1
print("ok: SQLite, laboratori 2 i 61 llavors")
