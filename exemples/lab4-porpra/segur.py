"""segur.py — solució del laboratori 4: la mateixa aplicació, sense els forats."""
import hashlib
import hmac
import logging
import os

from comu import connecta, pagina, serveix, taula

logging.basicConfig(level=logging.INFO)
ORDRES = {"id": "id", "assumpte": "assumpte", "estat": "estat"}      # els únics valors possibles
SAL_FALSA = os.urandom(16)


def resumeix(clau, sal):
    return hashlib.scrypt(clau.encode(), salt=sal, n=2**14, r=8, p=1)


def protegeix(funcio):
    """L'error, sencer, al registre; a l'usuari, un missatge que no explica res."""
    def embolcall(d):
        try:
            return funcio(d)
        except Exception:
            logging.exception("Error a %s", funcio.__name__)
            return 500, pagina("Hi ha hagut un problema", "Torna-ho a provar més tard.")
    return embolcall


@protegeix
def entra(d):
    usuari, clau = d.get("usuari", ""), d.get("clau", "")[:200]
    with connecta("web") as bd:
        fila = bd.execute("SELECT sal, resum FROM comptes WHERE usuari = %s", (usuari,)).fetchone()
    # Si l'usuari no existeix es fa la mateixa feina: el temps de resposta no ho delata.
    sal, resum = fila if fila else (SAL_FALSA, b"")
    if hmac.compare_digest(resumeix(clau, sal), resum):
        return 200, pagina(f"Hola, {usuari}", "")
    return 401, pagina("Usuari o contrasenya incorrectes", "")


@protegeix
def cerca(d):
    # Un nom de columna no pot ser un paràmetre: es tria d'una llista.
    ordre = ORDRES.get(d.get("ordre", "id"), "id")
    q = d.get("q", "")[:80].replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")
    with connecta("web") as bd:
        files = bd.execute(f"SELECT id, assumpte, estat FROM tiquets WHERE assumpte ILIKE %s ORDER BY {ordre} LIMIT 50", (f"%{q}%",)).fetchall()
    return 200, pagina("Tiquets", taula(files))


@protegeix
def tiquet(d):
    if not d.get("id", "").isascii() or not d.get("id", "").isdigit():
        return 400, pagina("Número de tiquet no vàlid", "")
    with connecta("web") as bd:
        files = bd.execute("SELECT id, assumpte, estat FROM tiquets WHERE id = %s", (int(d["id"][:9]),)).fetchall()
    return (200, pagina("Tiquet", taula(files))) if files else (404, pagina("No existeix", ""))


if __name__ == "__main__":
    serveix({"/entra": entra, "/cerca": cerca, "/tiquet": tiquet}, 8082)
