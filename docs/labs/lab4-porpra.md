# Lab 4 · Porpra: trencar i arreglar

| Camp | Valor |
| --- | --- |
| **Objectiu** | Explotar una aplicació amb injecció SQL, arreglar-la i **demostrar** que aguanta |
| **Lliçons** | L8 a L11 |
| **Durada** | 1 h 45 min, per parelles |

!!! danger "🔒 Només al laboratori"
    `vulnerable.py` és insegura a propòsit. Escolta només al teu equip i té una base de dades pròpia. Atacar una web sense permís és delicte, encara que
    «només sigui per provar».

## 1. Engega-la

```bash
cd SQL-Segur/exemples/lab4-porpra
docker compose up -d --build
```

| Adreça | Versió |
| --- | --- |
| <http://127.0.0.1:8081/cerca?q=vpn> | Vulnerable |
| <http://127.0.0.1:8082/cerca?q=vpn> | Segura (no en miris el codi fins al final) |

```python title="exemples/lab4-porpra/vulnerable.py"
--8<-- "exemples/lab4-porpra/vulnerable.py"
```

## 2. Equip vermell (40 min)

Des del navegador o amb `curl`, aconsegueix:

1. Entrar com a `anna.puig` sense saber la contrasenya (`/entra?usuari=…&clau=…`).
2. Veure els sous de tothom al cercador.
3. Treure les contrasenyes dels comptes.
4. **Modificar** un tiquet des del cercador.
5. Veure tots els tiquets des de `/tiquet?id=…`.
6. Esbrinar una dada a través del paràmetre `ordre`.

| Objectiu | Petició que ho demostra | Línia vulnerable | Com s'arregla |
| --- | --- | --- | --- |
| | | | |

??? tip "Pistes"
    - Una cometa sola i llegeix l'error: t'ensenya la consulta.
    - `--` converteix la resta en comentari. Deixa un espai al darrere (`%20` a l'adreça).
    - `UNION` necessita el mateix nombre de columnes i tipus compatibles.
    - A l'adreça, `%` s'escriu `%25`.

??? success "Els atacs"
    `python3 ataca.py 8081` els fa tots set.

    ```python title="exemples/lab4-porpra/ataca.py"
    --8<-- "exemples/lab4-porpra/ataca.py"
    ```

## 3. Equip blau (45 min)

Arregla una còpia de `vulnerable.py`. En acabar, passa-hi `ataca.py`: ha de dir **0 de 7**.

| Capa | Què has de fer |
| --- | --- |
| Consultes | Paràmetres a tot arreu; els noms de columna, d'una llista |
| Contrasenyes | Resum amb sal (`hashlib.scrypt`) i comparació en temps constant |
| Permisos | Un compte que només llegeixi el que fa servir |
| Errors | Al registre, no a la pantalla |

??? success "Una solució"
    ```python title="exemples/lab4-porpra/segur.py"
    --8<-- "exemples/lab4-porpra/segur.py"
    ```

    ```sql title="exemples/lab4-porpra/prepara.sql"
    --8<-- "exemples/lab4-porpra/prepara.sql"
    ```

    Per crear-hi un compte: `docker compose run --rm segur python alta.py anna.puig`.

## 4. I si falla una capa?

Torna a posar **un sol** forat a la versió segura (treu els paràmetres de `cerca`) i prova de llegir els sous. Què ho atura ara? Això és defensa en
profunditat.

## Què s'entrega

1. La taula de l'equip vermell.
2. El codi arreglat i la sortida d'`ataca.py` contra les dues versions.
3. Mig full: si només poguessis fer **una** de les quatre coses avui, quina, i per què.

En acabar: `docker compose down -v`.
