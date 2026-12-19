#!/usr/bin/env python3
"""Reprodueix, comprova i grava les demos del curs (només biblioteca estàndard).

  python3 demo.py l03                 pas a pas: Retorn escriu l'ordre, Retorn l'executa
  python3 demo.py l03 --motor ma      el mateix, a MariaDB (per defecte, PostgreSQL: pg)
  python3 demo.py --prova             comprova els resultats de totes, als dos motors
  python3 demo.py --grava CARPETA     en desa la gravació i el text
  python3 demo.py --carrega           torna a deixar la base «empresa» com al principi

Format dels fitxers .demo: una línia, un prefix. Si porta «pg» o «ma», només és per a aquell motor.
  # text            explicació                   $ SQL             s'executa com a administrador
  > text            continuació de l'ordre       $ [anna] SQL      s'executa en la sessió de l'usuari «anna»
  ? text            ha de sortir al resultat     $ [b] & SQL       no n'espera el resultat (bloquejos)
  ! text            NO ha de sortir              $ [b] .           recull el resultat que faltava

Connexió: per defecte, els contenidors de ../compose.yaml. Amb SQL_DIRECTE=1, els clients locals.
"""
import argparse
import json
import os
import pathlib
import queue
import re
import shlex
import subprocess
import sys
import threading
import time

AQUI = pathlib.Path(__file__).resolve().parent
BASE = AQUI.parent / "base"
MOTORS = {"pg": "PostgreSQL 18", "ma": "MariaDB 11.8"}
CLAU_DEMO = "demo-Curs-2026"      # dels usuaris que creen les demos; no és la de cap servidor
COMPOSE = ["docker", "compose", "-f", str(AQUI.parent / "compose.yaml"), "exec", "-T"]
DIRECTE = os.environ.get("SQL_DIRECTE") == "1"


def client(motor, usuari=None, base="empresa"):
    """Ordre del client de consola per a un usuari (None: administrador)."""
    if motor == "pg":
        ordre = ["psql", "-X", "-q", "-U", usuari or "postgres", "-d", base, "-v", "VERBOSITY=terse", "-P", "pager=off"]
        if DIRECTE:
            return ordre
        # 2>&1 DINS del contenidor: Docker porta errors i resultats per canals separats i se'n perd l'ordre.
        return COMPOSE + ["postgres", "sh", "-c", f"exec {shlex.join(ordre)} 2>&1"]
    opcions = ["--table", "--force", "--unbuffered", "--show-warnings", base]
    if DIRECTE:
        return ["mariadb", f"-u{usuari or 'root'}", *([f"-p{CLAU_DEMO}"] if usuari else []), *opcions]
    clau = f"-p{CLAU_DEMO}" if usuari else '-p"$(cat /run/secrets/clau_admin)"'
    return COMPOSE + ["mariadb", "sh", "-c", f"exec mariadb -u{usuari or 'root'} {clau} " + " ".join(opcions) + " 2>&1"]


class Sessio:
    """Una connexió oberta: conserva transaccions i variables entre ordres."""

    def __init__(self, motor, usuari=None):
        self.motor, self.n, self.linies = motor, 0, queue.Queue()
        self.proces = subprocess.Popen(client(motor, usuari), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", bufsize=1)
        threading.Thread(target=self._llegeix, daemon=True).start()

    def _llegeix(self):
        for linia in self.proces.stdout:
            self.linies.put(linia.rstrip("\n"))
        self.linies.put(None)

    def envia(self, sql):
        self.n += 1
        marca = f"\\echo @@{self.n}" if self.motor == "pg" else f"\\! echo @@{self.n}"
        try:
            self.proces.stdin.write(f"{sql}\n{marca}\n")
            self.proces.stdin.flush()
        except BrokenPipeError:
            pass                                    # la connexió s'ha rebutjat: el missatge ja és a la cua

    def recull(self, segons=30.0):
        sortida, limit = [], time.monotonic() + segons
        while True:
            linia = self.linies.get(timeout=max(0.01, limit - time.monotonic()))
            if linia is None:
                self.linies.put(None)
                break
            if linia == f"@@{self.n}":
                break
            # Fora números de línia, hores i noms de guió: així el text és igual cada vegada.
            linia = re.sub(r"^(?:psql:.*?: )?(ERROR|NOTICE|WARNING|FATAL)", r"\1", linia)
            linia = re.sub(r"^(ERROR .*?) at line \d+:", r"\1:", linia)
            sortida.append(linia)
        # El client de MariaDB repeteix l'ordre entre guions abans d'un error: aquí ja es veu.
        if sortida and re.fullmatch("-{14}", sortida[0]) and "-" * 14 in sortida[1:]:
            sortida = sortida[sortida.index("-" * 14, 1) + 1:]
            while sortida and not sortida[0].strip():
                sortida.pop(0)
        while sortida and not sortida[-1].strip():
            sortida.pop()
        return sortida

    def tanca(self):
        try:
            self.proces.stdin.close()
            self.proces.wait(5)
        except (OSError, subprocess.TimeoutExpired):
            self.proces.kill()


def administra(motor, sql, base):
    ordre = client(motor, base=base)
    if motor == "pg":
        sql = "\\set ON_ERROR_STOP 1\n" + sql
    else:
        ordre = [o.replace(" --force", "") for o in ordre if o != "--force"]
    r = subprocess.run(ordre, input=sql, text=True, encoding="utf-8", capture_output=True)
    if r.returncode:
        sys.exit(f"No puc preparar {MOTORS[motor]}. Has executat ./prepara.sh?\n{r.stderr}{r.stdout}")


def carrega(motor):
    """Deixa la base com al principi i treu els usuaris que hagin creat les demos."""
    if motor == "pg":
        administra(motor, "DROP DATABASE IF EXISTS empresa WITH (FORCE);\nCREATE DATABASE empresa;\n"
                   "SELECT format('DROP ROLE %I', rolname) FROM pg_roles WHERE oid >= 16384 \\gexec\n", "postgres")
    else:
        administra(motor, "DROP DATABASE IF EXISTS empresa; CREATE DATABASE empresa CHARACTER SET utf8mb4;\n"
                   "BEGIN NOT ATOMIC\n  DECLARE fi BOOL DEFAULT FALSE; DECLARE ordre TEXT;\n"
                   "  DECLARE c CURSOR FOR SELECT IF(is_role = 'Y', CONCAT('DROP ROLE `', user, '`'),\n"
                   "    CONCAT('DROP USER `', user, '`@`', host, '`')) FROM mysql.user\n"
                   "    WHERE user NOT IN ('root', 'mysql', 'mariadb.sys', 'healthcheck', 'PUBLIC', '');\n"
                   "  DECLARE CONTINUE HANDLER FOR NOT FOUND SET fi = TRUE;\n  OPEN c;\n"
                   "  treu: LOOP FETCH c INTO ordre; IF fi THEN LEAVE treu; END IF; EXECUTE IMMEDIATE ordre; END LOOP;\nEND;\n"
                   .replace("\nEND;\n", "\nEND//\n").replace("BEGIN NOT", "DELIMITER //\nBEGIN NOT") + "DELIMITER ;\n", "mysql")
    dades = "".join((BASE / f).read_text(encoding="utf-8") for f in ("esquema.sql", "dades.sql"))
    administra(motor, dades, "empresa")


def llegeix(fitxer, motor):
    passos = []
    for linia in fitxer.read_text(encoding="utf-8").splitlines():
        if not linia.strip():
            continue
        m = re.match(r"^([#$>?!])(pg|ma)?(?: (.*))?$", linia)
        if not m:
            sys.exit(f"Línia no vàlida a {fitxer.name}: {linia}")
        tipus, quin, text = m[1], m[2], m[3] or ""
        if tipus == ">":
            if passos and passos[-1] is not None:
                passos[-1]["text"] += "\n" + text
            continue
        if quin and quin != motor:
            if tipus == "$":
                passos.append(None)                 # les continuacions d'aquesta ordre també se salten
            continue
        pas = {"tipus": tipus, "text": text, "sessio": None, "espera": True}
        if tipus == "$" and (s := re.match(r"^\[(\w+)\] (& )?(.*)$", text, re.S)):
            pas |= {"sessio": s[1], "espera": not s[2], "text": s[3]}
        passos.append(pas)
    return [p for p in passos if p]


def reprodueix(fitxer, motor, mode, events=None):
    carrega(motor)
    sessions, fallades, sortida, rellotge = {}, 0, [], [0.3]

    def escriu(text, pausa=0.0):
        if events is None:
            if mode != "prova":
                print(text.replace("\r\n", "\n"), end="", flush=True)
        else:
            events.append([round(rellotge[0], 3), "o", text])
            rellotge[0] += pausa

    for p in llegeix(fitxer, motor):
        if p["tipus"] == "#":
            escriu(f"\r\n\x1b[1m-- {p['text']}\x1b[0m\r\n", 2.0)
        elif p["tipus"] == "$":
            nom = p["sessio"]
            if nom not in sessions:
                # «a» i «b» són dues sessions de l'administrador; la resta, usuaris de debò.
                sessions[nom] = Sessio(motor, None if nom in (None, "a", "b") else nom)
            sessio = sessions[nom]
            indicador = f"\x1b[36m{nom or 'admin'}@empresa>\x1b[0m "
            if p["text"] == ".":
                escriu(f"\r\n\x1b[2m(la sessió {nom} continua)\x1b[0m\r\n", 0.8)
            else:
                escriu(indicador, 0.3)
                if mode == "manual":
                    input()
                for c in p["text"].replace("\n", "\r\n     > ") if events is not None else [p["text"].replace("\n", "\r\n     > ")]:
                    escriu(c, 0.022)
                if mode == "manual":
                    input()
                else:
                    escriu("\r\n", 0.4)
                sessio.envia(p["text"])
            if p["espera"]:
                sortida = sessio.recull()
            else:
                time.sleep(1.0)
                sortida = [f"(la sessió {nom} es queda esperant…)"] if sessio.linies.empty() else sessio.recull()
            for linia in sortida:
                escriu(linia + "\r\n", 0.03)
            if events is not None:
                rellotge[0] += 1.8
        elif mode == "prova" or events is not None:
            net = " ".join(" ".join(sortida).split())
            te = " ".join(p["text"].split()) in net
            if te != (p["tipus"] == "?"):
                fallades += 1
                print(f"   FALLA {motor} {fitxer.stem}: {'falta' if p['tipus'] == '?' else 'sobra'} «{p['text']}»")
                print("\n".join("         | " + l for l in sortida))
    for s in sessions.values():
        s.tanca()
    return fallades


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("demo", nargs="?", default="")
    a.add_argument("--motor", choices=MOTORS)
    a.add_argument("--prova", action="store_true")
    a.add_argument("--grava", type=pathlib.Path)
    a.add_argument("--carrega", action="store_true")
    a.add_argument("--llista", action="store_true")
    o = a.parse_args()
    motors = [o.motor] if o.motor else list(MOTORS)
    if o.carrega:
        for m in motors:
            carrega(m)
            print(f"{MOTORS[m]}: base «empresa» carregada")
        return 0
    if not re.fullmatch(r"[a-z0-9-]*", o.demo):
        sys.exit("Nom de demo no vàlid")
    fitxers = sorted(AQUI.glob(f"{o.demo}*.demo"))
    if not fitxers:
        sys.exit(f"No trobo la demo «{o.demo}»")
    if o.llista:
        for f in fitxers:
            print(f"{f.stem:22} {f.read_text(encoding='utf-8').splitlines()[0][2:]}")
        return 0
    if o.prova or o.grava:
        fallades = 0
        for m in motors:
            for f in fitxers:
                print(f"=== {f.stem} ({MOTORS[m]})", flush=True)
                events = [] if o.grava else None
                fallades += reprodueix(f, m, "prova", events)
                if o.grava:
                    desti = o.grava / m
                    desti.mkdir(parents=True, exist_ok=True)
                    cap = {"version": 2, "width": 100, "height": 28, "title": f"{f.stem} · {MOTORS[m]}"}
                    (desti / f"{f.stem}.cast").write_text(
                        "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in [cap, *events]), encoding="utf-8")
                    pla = re.sub(r"\x1b\[[0-9;]*m", "", "".join(e[2] for e in events)).replace("\r\n", "\n")
                    (desti / f"{f.stem}.txt").write_text(pla.strip() + "\n", encoding="utf-8")
        print(f"\n{len(fitxers)} demos × {len(motors)} motors, {fallades} comprovacions fallades")
        return int(fallades > 0)
    if len(fitxers) > 1:
        sys.exit("Tria'n una: " + ", ".join(f.stem for f in fitxers))
    return reprodueix(fitxers[0], o.motor or "pg", "manual")


if __name__ == "__main__":
    sys.exit(main())
