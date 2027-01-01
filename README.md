# SQL segur

**🌐 Web: <https://diegogonzalez48.github.io/SQL-Segur/>**

Curs de **SQL** amb demos i **seguretat des de la primera consulta**, sobre **PostgreSQL 18** i **MariaDB 11.8 LTS**, amb una ampliació per a
administradors. CFGS ASIX, perfil professional en ciberseguretat (material de suport per a 0372, 0376, 0377, C037, C038 i 0379).

| Part | Contingut |
| --- | --- |
| [L0–L5](docs/l00-que-es.md) | Consultar: filtres, NULL, unions, grups, subconsultes |
| [L6–L7](docs/l06-disseny.md) | Disseny de taules i transaccions |
| [L8–L12](docs/l08-injeccio.md) | Injecció, rols, permisos per fila, connexions, auditoria |
| [Labs 1–4](docs/labs/lab1-auditor.md) | Auditor, incident, rescat a un moment concret, exercici porpra |
| [A1–A4](docs/ampliacio/a1-procediments.md) | Procediments, índexs, còpies, replicació |

## Engegar-ho

```bash
git clone https://github.com/diegogonzalez48/SQL-Segur.git
cd SQL-Segur/exemples
./prepara.sh                          # cal Docker i Python 3
python3 demos/demo.py l08             # una demo, pas a pas
```

## Proves

```bash
python3 proves/prova-sqlite.py        # esquema, dades i solucions també a SQLite
proves/prova-labs.sh                  # demos i laboratoris sencers (crea i esborra els seus contenidors)
```

**Provat el 19/12/2026** amb Docker a `ubuntu-26.04`: 15 demos als dos motors, auditors, set atacs contra les dues versions del lab 4, rescat a un
moment concret i replicació en cadena amb caiguda del primari. **No provat:** l'annex de SQL Server, la rèplica de MariaDB, pgAudit i `postgres_fdw`.

`exemples/lab4-porpra/vulnerable.py` és **insegura a propòsit**: només per al laboratori.

## Web i manteniment

Es genera amb [Zensical](https://zensical.org/) i es publica a GitHub Pages amb cada `push` a `main` (Settings → Pages → Source: GitHub Actions).

| Component | Versió | Fi de suport |
| --- | --- | --- |
| PostgreSQL (contingut) | 18 | 14/11/2030 |
| MariaDB (contingut) | 11.8 LTS | 4/6/2028 |
| psycopg (lab 4) | 3.3.2, al `Dockerfile` | — |
| asciinema-player | 3.19.0, a `docs/assets/asciinema/` | — (actualització manual) |
| Zensical | 0.1.8 (beta, MIT) | — |

- `exemples.yml`: totes les proves, a cada canvi i l'1 de cada mes. `auditoria.yml`: `pip-audit`, ShellCheck i enllaços. Dependabot, cada dilluns.

Els dibuixos són a `docs/assets/images/` i es generen amb `python3 eines/dibuixos/genera.py` (només biblioteca estàndard). No es retoquen a mà.

Contingut: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca).
