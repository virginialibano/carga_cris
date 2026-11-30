"""DescargasCris: ejecuta un SELECT (fichero .sql) en Oracle y vuelca el resultado a CSV."""
import argparse
import csv
import os
import sys

import oracledb
from dotenv import load_dotenv


def leer_sql(ruta: str) -> str:
    with open(ruta, encoding="utf-8") as f:
        sql = f.read().strip()
    # Quita el ';' final, que Oracle rechaza desde el driver
    sql = sql.rstrip(";").strip()
    if not sql.lower().startswith(("select", "with")):
        raise ValueError("El fichero SQL debe contener un SELECT")
    return sql


load_dotenv()


def conectar() -> oracledb.Connection:
    try:
        return oracledb.connect(
            user=os.environ["ORACLE_USER"],
            password=os.environ["ORACLE_PASSWORD"],
            dsn=os.environ["ORACLE_DSN"],
        )
    except KeyError as e:
        raise SystemExit(f"Falta la variable de entorno {e.args[0]}")


def descargar(ruta_sql: str, ruta_salida: str, separador: str = ";") -> int:
    sql = leer_sql(ruta_sql)
    with conectar() as conn, conn.cursor() as cur:
        cur.execute(sql)
        cabecera = [c[0] for c in cur.description]
        filas = 0
        with open(ruta_salida, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=separador)
            w.writerow(cabecera)
            while lote := cur.fetchmany(1000):
                w.writerows(lote)
                filas += len(lote)
    return filas


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sql", help="Fichero .sql con el SELECT")
    p.add_argument("-o", "--salida", default="salida/resultado.csv")
    p.add_argument("-s", "--separador", default=";")
    a = p.parse_args()
    os.makedirs(os.path.dirname(a.salida) or ".", exist_ok=True)
    n = descargar(a.sql, a.salida, a.separador)
    print(f"{n} filas escritas en {a.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
