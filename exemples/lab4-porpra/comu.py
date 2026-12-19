"""comu.py — el que comparteixen les dues versions: un servidor web mínim i les plantilles."""
import html
import http.server
import os
import urllib.parse

import psycopg


def connecta(usuari):
    # La clau arriba per la variable PGPASSWORD o per ~/.pgpass, mai escrita al codi.
    return psycopg.connect(host=os.environ.get("BD_HOST"), dbname="empresa", user=usuari, autocommit=True)


def pagina(titol, cos):
    return f"<!doctype html><meta charset=utf-8><title>{html.escape(titol)}</title><h1>{html.escape(titol)}</h1>{cos}"


def taula(files):
    return "<table border=1>" + "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in f) + "</tr>" for f in files) + "</table>"


def serveix(rutes, port):
    class Gestor(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            dades = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
            codi, cos = rutes.get(url.path, lambda d: (404, "No existeix"))(dades)
            self.send_response(codi)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(cos.encode())

        def log_message(self, *_):
            pass

    print(f"http://127.0.0.1:{port}/cerca?q=vpn")
    http.server.ThreadingHTTPServer((os.environ.get("ESCOLTA", "127.0.0.1"), port), Gestor).serve_forever()
