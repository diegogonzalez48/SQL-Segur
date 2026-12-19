"""vulnerable.py — APLICACIÓ INSEGURA A PROPÒSIT (laboratori 4). No n'aprofitis cap tros."""
from comu import connecta, pagina, serveix, taula


def entra(d):
    sql = f"SELECT usuari FROM comptes_insegurs WHERE usuari = '{d.get('usuari', '')}' AND clau = '{d.get('clau', '')}'"
    try:
        with connecta("web_insegur") as bd:
            fila = bd.execute(sql).fetchone()
    except Exception as e:
        return 500, pagina("Error", f"<pre>{e}\n{sql}</pre>")
    return (200, pagina(f"Hola, {fila[0]}", "")) if fila else (401, pagina("Contrasenya incorrecta", ""))


def cerca(d):
    sql = f"SELECT id, assumpte, estat FROM tiquets WHERE assumpte ILIKE '%{d.get('q', '')}%' ORDER BY {d.get('ordre', 'id')}"
    try:
        with connecta("web_insegur") as bd:
            cursor = bd.execute(sql)
            while cursor.nextset():        # amb diverses ordres, es queda amb l'última
                pass
            return 200, pagina("Tiquets", taula(cursor.fetchall() if cursor.description else []))
    except Exception as e:
        return 500, pagina("Error", f"<pre>{e}\n{sql}</pre>")


def tiquet(d):
    with connecta("web_insegur") as bd:
        return 200, pagina("Tiquet", taula(bd.execute(f"SELECT * FROM tiquets WHERE id = {d.get('id', '0')}").fetchall()))


if __name__ == "__main__":
    serveix({"/entra": entra, "/cerca": cerca, "/tiquet": tiquet}, 8081)
