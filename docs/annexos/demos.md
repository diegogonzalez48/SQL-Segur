# D · Les demos a classe

```bash
cd SQL-Segur/exemples && ./prepara.sh
python3 demos/demo.py --llista
python3 demos/demo.py l08                # pas a pas: Retorn escriu l'ordre, Retorn l'executa
python3 demos/demo.py l08 --motor ma     # a MariaDB
```

El mode pas a pas va bé per projectar: atura't abans de cada ordre i pregunta «què creieu que sortirà?». Cada demo **torna a carregar la base** i
esborra els usuaris que no són del sistema: no la facis servir contra cap altre servidor.

## Com s'escriu una demo

```text
# Text que s'explica                     #pg / #ma   només en aquell motor
$ SELECT …;                              $pg / $ma   ordre només per a aquell motor
> continuació de l'ordre
$ [pere] SELECT …;                       en la sessió de l'usuari «pere»
$ [b] & UPDATE …;                        no n'espera el resultat: per ensenyar bloquejos
$ [b] .                                  recull el resultat que faltava
? text que ha de sortir                  ! text que NO ha de sortir
```

`python3 demos/demo.py --prova` comprova totes les línies `?` i `!` als dos motors. Ho fa també el workflow `exemples.yml`, a cada canvi i l'1 de cada
mes, juntament amb els laboratoris.

## Tornar a gravar

```bash
python3 demos/demo.py --grava ../docs/demos
```

!!! info "Què és real i què no"
    Les ordres i els resultats són reals. El ritme amb què s'escriuen el posa el programa. Gravat el 19/12/2026 amb els paquets d'Ubuntu 26.04
    (PostgreSQL 18.7 i MariaDB 11.8.6); les proves s'han fet, a més, amb les imatges oficials de Docker.
