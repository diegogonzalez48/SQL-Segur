"""alta.py — desa el resum d'una contrasenya per a segur.py.   Ús: python3 alta.py anna.puig   (demana la clau)"""
import getpass
import os
import sys

from comu import connecta
from segur import resumeix

usuari = sys.argv[1]
clau = os.environ.get("CLAU_NOVA") or getpass.getpass("Contrasenya nova: ")
if len(clau) < 12:
    sys.exit("Com a mínim, 12 caràcters")
sal = os.urandom(16)
with connecta("postgres") as bd:
    bd.execute("INSERT INTO comptes VALUES (%s, %s, %s) ON CONFLICT (usuari) DO UPDATE SET sal = EXCLUDED.sal, resum = EXCLUDED.resum",
               (usuari, sal, resumeix(clau, sal)))
print(f"Compte de {usuari} desat")
