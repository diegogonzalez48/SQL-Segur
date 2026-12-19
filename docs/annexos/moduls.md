# E · Ús als mòduls

Material de suport transversal: no és un mòdul i no canvia cap programació.

| Mòdul | On encaixa | Què en pots fer servir |
| --- | --- | --- |
| **0372** Gestió de bases de dades (1r) | Disseny, consultes, edició, transaccions, guions | L0–L7, A1 |
| **0377** Administració de SGBD | Vegeu la taula de sota | L9–L12, A1–A4, labs 1 i 3 |
| **0376** Implantació d'aplicacions web | Accés a dades des de l'aplicació | L8, [lab 4](../labs/lab4-porpra.md) |
| **C037** Seguretat en sistemes, xarxes i serveis | A5 (aplicacions web) i bastionatge de serveis | L8–L12, labs 1 i 4 |
| **C038** Ciberseguretat i hacking ètic | A5 (web) i A7 (forense) | L8, labs [2](../labs/lab2-incident.md) i 4 |
| **0379** Projecte intermodular | Base de dades de la solució | L6, L9, A3 |

## 0377, criteri per criteri

| RA | Criteris | Al curs |
| --- | --- | --- |
| 1 · Implanta | 1.1–1.10 | L0, annexos A i C |
| 2 · Configura | 2.1–2.8 | L11, [lab 1](../labs/lab1-auditor.md), A2 |
| 3 · Control d'accés | 3.1, 3.3–3.8 | L9, L10 |
| | 3.2 Sinònims | [Annex B](sqlserver.md) |
| 4 · Automatitza | 4.1–4.8 | A1, L12 |
| 5 · Optimitza | 5.1–5.6 | A2 |
| | 5.7 Alertes, 5.8 Sistema operatiu | **No cobert**: cal afegir-hi una pràctica (per exemple, amb Zabbix) |
| 6 · Disponibilitat | 6.1–6.7 | A4 |

## Per a exàmens

`exemples/base/genera.py LLAVOR` fa unes altres dades amb la mateixa estructura i amb casos difícils: NULL, empats, un departament buit. Serveix per
comprovar que una consulta és correcta **de debò**. No publiquis la llavor de l'examen. L'esquema, les dades i el generador funcionen també a SQLite.

## Altres guies transversals

- [Bash segur](https://diegogonzalez48.github.io/Bash-Segur/) i [PowerShell segur](https://diegogonzalez48.github.io/PowerShell-Segur/): la injecció,
  en un altre llenguatge.
- [Docker CE segur](https://diegogonzalez48.github.io/Docker-CE-Segur/): els contenidors que fa servir aquest curs.
