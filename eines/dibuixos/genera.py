"""Genera els dibuixos del web.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. L'estil (estil.py) és el mateix a tots els mòduls.
"""
from estil import *


def esquema():
    d = Dibuix("esquema-empresa", 440, "La base del curs, d'un cop d'ull",
        "Un departament té molts empleats. Un empleat pot tenir un cap, que és un altre empleat, diversos equips i diversos tiquets. La taula accessos no està lligada a ningú.")
    def t(x, y, n, cols, c, w=190):
        h = 32 + 20 * len(cols); d.caixa(x, y, w, h, FONS, C[c][0], 7, 1.8); d.caixa(x, y, w, 27, C[c][0], C[c][0], 7, 1.8); d.text(x + w / 2, y + 19, n, 14, "#ffffff", pes=700)
        for i, k in enumerate(cols): d.text(x + 12, y + 46 + i * 20, k, 13, TARONJA if k.endswith("_id") else TINTA, "start", 700 if k.endswith("_id") else 400, True)
    def pota(x, y): d.linia([(x - 14, y), (x, y - 9)], TINTA, 2); d.linia([(x - 14, y), (x, y + 9)], TINTA, 2)
    t(28, 92, "departaments", ("id", "nom", "pressupost"), "b"); t(300, 92, "empleats", ("id", "nom", "usuari", "departament_id", "cap_id", "sou, data_alta"), "t"); t(582, 64, "equips", ("id", "nom, tipus", "empleat_id"), "l"); t(582, 190, "tiquets", ("id", "empleat_id", "assumpte", "prioritat, estat"), "o"); t(28, 236, "accessos", ("id, usuari, ip", "moment", "resultat"), "g")
    d.linia([(220, 130), (298, 130)], TINTA, 2.2); pota(298, 130); d.linia([(492, 130), (580, 130)], TINTA, 2.2); pota(580, 130); d.linia([(536, 130), (536, 250), (580, 250)], TINTA, 2.2); pota(580, 250)
    d.linia([(350, 246), (350, 284), (440, 284), (440, 246)], TARONJA, 2.2, fletxa=True); d.text(395, 304, "el cap també és un empleat", 13, TARONJA, pes=600)
    d.nota(350, "El costat amb tres potes vol dir «molts». En taronja, les columnes que lliguen una taula amb una altra.", "accessos va a part a propòsit: hi ha intents amb usuaris que no existeixen.")
    return d


def joins():
    d = Dibuix("join-o-left-join", 440, "Qui es queda fora?",
        "Amb tres empleats, un sense departament, JOIN en torna dos i LEFT JOIN en torna tres, amb NULL al departament de qui no en té.")
    def t(x, y, n, caps, files, c, w):
        d.text(x + w / 2, y - 8, n, 14, C[c][0], pes=700); d.caixa(x, y, w, 28 + 26 * len(files), FONS, C[c][0], 7, 1.7); d.caixa(x, y, w, 26, C[c][1], C[c][0], 7, 1.7); k = w / len(caps)
        for j, h in enumerate(caps): d.text(x + k * (j + .5), y + 18, h, 13, C[c][0], pes=700)
        for i, f in enumerate(files):
            for j, v in enumerate(f): d.text(x + k * (j + .5), y + 46 + i * 26, v, 13.5, VERMELL if v in ("NULL", "—") else TINTA, pes=700 if v in ("NULL", "—") else 400)
    t(28, 88, "empleats", ("nom", "dep."), (("Marta", "1"), ("Joan", "2"), ("Iris", "—")), "b", 180); t(230, 88, "departaments", ("id", "nom"), (("1", "Vendes"), ("2", "Suport"), ("3", "Legal")), "l", 180)
    t(480, 88, "JOIN", ("empleat", "departament"), (("Marta", "Vendes"), ("Joan", "Suport")), "t", 292); t(480, 228, "LEFT JOIN", ("empleat", "departament"), (("Marta", "Vendes"), ("Joan", "Suport"), ("Iris", "NULL")), "o", 292)
    d.linia([(414, 140), (474, 128)], TEAL, 3, fletxa=True); d.linia([(414, 156), (474, 266)], TARONJA, 3, fletxa=True)
    d.text(28, 232, "JOIN: només els que tenen parella.", 15, TEAL, "start", 700); d.text(28, 254, "La Iris no surt, i ningú no avisa.", 14, anc="start"); d.text(28, 292, "LEFT JOIN: tots els de l'esquerra.", 15, TARONJA, "start", 700); d.text(28, 314, "La Iris surt, amb un forat.", 14, anc="start")
    d.nota(350, "«Legal» no surt a cap dels dos: és a la dreta i no té ningú. Amb RIGHT o FULL JOIN sí que hi seria.", "Una condició sobre la taula de la dreta va a l'ON. Si va al WHERE, el LEFT JOIN es torna un JOIN.")
    return d


def rescat():
    d = Dibuix("rescat-wal", 340, "Tornar just abans de l'error",
        "Còpia base a les dues, registres WAL arxivats durant el matí i un DELETE a les 11:42:08. Es restaura la còpia i es refan els canvis fins a les 11:42:07.")
    d.linia([(40, 150), (768, 150)], TINTA, 3, fletxa=True); d.disc(90, 102, 70, 50, "b"); d.text(90, 178, "02:00", 14, pes=700, mono=True); d.text(90, 197, "còpia base", 13, SUAU); d._(f'<circle cx="90" cy="150" r="7" fill="{BLAU}"/>')
    for i in range(6): d.caixa(150 + i * 70, 84, 62, 40, TEAL_C, TEAL, 6, 1.6); d.text(181 + i * 70, 109, "WAL", 14, TEAL, pes=700)
    d.text(360, 178, "cada canvi, apuntat i arxivat", 14, TEAL, pes=600); d.linia([(576, 66), (576, 168)], TEAL, 3.4); d.text(568, 204, "11:42:07", 14, TEAL, "end", 700, True); d.text(568, 222, "recovery_target_time", 13, TEAL, "end", 600, True)
    d.creu(604, 150); d.text(596, 190, "11:42:08", 14, VERMELL, "start", 700, True); d.text(596, 208, "DELETE sense WHERE", 13, VERMELL, "start", 600)
    d.nota(244, "Es restaura la còpia i es tornen a fer els canvis, un per un, fins al segon d'abans.", "Calen tots els WAL des de la còpia: si en falta un, s'acaba allà.", "Es fa en un altre servidor: el que s'ha espatllat no es toca fins que l'altre funciona.")
    return d


desa(esquema, joins, rescat)
