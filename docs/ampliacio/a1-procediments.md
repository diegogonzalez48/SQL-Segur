# A1 · Procediments i disparadors

!!! abstract "En 1 minut"
    Un **procediment** és un guió desat dins de la base de dades. Una **funció** torna un valor. Un **disparador** s'executa sol quan canvia
    una taula. Serveixen per a regles que s'han de complir **vingui d'on vingui** el canvi.

## Demo

<div class="demo" data-demo="a1-procediments"></div>

??? example "La demo en text"
    === "PostgreSQL 18"

        ```text
        --8<-- "docs/demos/pg/a1-procediments.txt"
        ```

    === "MariaDB 11.8"

        ```text
        --8<-- "docs/demos/ma/a1-procediments.txt"
        ```

## Quan sí i quan no

| Sí | No |
| --- | --- |
| Auditoria | Tota la lògica de l'aplicació |
| Tasques de manteniment | Enviar correus o cridar altres serveis |
| Donar permís per fer **una** cosa concreta | Amagar una regla que ningú sap que existeix |

## El llenguatge

| | PostgreSQL (PL/pgSQL) | MariaDB |
| --- | --- | --- |
| Variable | `DECLARE n INTEGER := 0;` | `DECLARE n INT DEFAULT 0;` |
| Desar un resultat | `SELECT … INTO n` | `SELECT … INTO n` |
| Condició | `IF … THEN … ELSIF … END IF;` | `IF … THEN … ELSEIF … END IF;` |
| Bucle | `FOR fila IN SELECT … LOOP … END LOOP;` | Cursor, `LOOP` i `LEAVE` |
| Error propi | `RAISE EXCEPTION '…'` | `SIGNAL SQLSTATE '45000' …` |
| Capturar errors | `EXCEPTION WHEN …` | `DECLARE … HANDLER FOR …` |
| SQL dinàmic segur | `EXECUTE format('… %I', taula) USING valor` | `EXECUTE IMMEDIATE '… ?' USING valor` |

```sql title="Manteniment: esborrar accessos antics a trossos, sense bloquejar la taula (PostgreSQL)"
CREATE PROCEDURE neteja_accessos(dies INTEGER) LANGUAGE plpgsql AS $$
DECLARE
  tocades INTEGER;
BEGIN
  IF dies < 30 THEN
    RAISE EXCEPTION 'Cal conservar com a mínim 30 dies';
  END IF;
  LOOP
    DELETE FROM accessos WHERE id IN (SELECT id FROM accessos WHERE moment < now() - make_interval(days => dies) LIMIT 1000);
    GET DIAGNOSTICS tocades = ROW_COUNT;
    EXIT WHEN tocades = 0;
    COMMIT;
  END LOOP;
END $$;
```

## Programar-ho

| Motor | Amb què |
| --- | --- |
| PostgreSQL | Un temporitzador de systemd amb `psql`, o l'extensió `pg_cron` |
| MariaDB | `SET GLOBAL event_scheduler = ON;` i `CREATE EVENT neteja ON SCHEDULE EVERY 1 DAY DO CALL …;` |

!!! danger "🔒 Seguretat: amb els permisos de qui s'executa?"
    | | PostgreSQL | MariaDB |
    | --- | --- | --- |
    | Per defecte | Qui la crida (`INVOKER`) | **Qui l'ha creat** (`DEFINER`) |
    | Qui la pot executar | **Tothom**, si no es treu | Qui té `EXECUTE` |

    - PostgreSQL: `REVOKE EXECUTE … FROM PUBLIC`, i amb `SECURITY DEFINER`, sempre `SET search_path` fix.
    - MariaDB: un procediment creat per `root` fa coses com a `root`. `SQL SECURITY INVOKER`, o un creador sense privilegis.
    - El SQL dinàmic, amb `USING` i `%I`. Enganxant textos, torna la [injecció](../l08-injeccio.md).

## Comprova què has après

??? question "Vols que suport pugui tancar tiquets però no modificar-ne res més. Com?"
    `GRANT EXECUTE` sobre `tanca_tiquet`, amb `SECURITY DEFINER`, i cap `UPDATE` sobre la taula.

## Repte

Un disparador que impedeixi abaixar la prioritat d'un tiquet que encara no està tancat.

??? success "Solució (PostgreSQL)"
    ```sql
    CREATE FUNCTION no_abaixis() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      RAISE EXCEPTION 'No es pot abaixar la prioritat del tiquet %', OLD.id;
    END $$;
    CREATE TRIGGER prioritat_no_baixa BEFORE UPDATE OF prioritat ON tiquets
      FOR EACH ROW WHEN (NEW.prioritat < OLD.prioritat AND NEW.estat <> 'tancat') EXECUTE FUNCTION no_abaixis();
    ```
