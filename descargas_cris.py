"""DescargasCris: ejecuta un SELECT (fichero .sql) en Oracle y vuelca el resultado a CSV."""
import argparse
import csv
import os
import sys
import zipfile

import oracledb
from dotenv import load_dotenv


def extraer_zips(entrada: str, destino: str) -> list[str]:
    """Extrae en `destino` todos los .zip de `entrada`. Devuelve los ficheros extraídos."""
    os.makedirs(entrada, exist_ok=True)
    os.makedirs(destino, exist_ok=True)
    zips = sorted(f for f in os.listdir(entrada) if f.lower().endswith(".zip"))
    if not zips:
        raise SystemExit(f"No hay ningún fichero .zip en la carpeta '{entrada}'")
    extraidos: list[str] = []
    for nombre in zips:
        with zipfile.ZipFile(os.path.join(entrada, nombre)) as z:
            z.extractall(destino)  # extractall descarta rutas absolutas y '..'
            extraidos += z.namelist()
        print(f"Extraído {nombre}", file=sys.stderr)
    return extraidos


def renombrar_origin(destino: str, ficheros: list[str], palabra: str = "personas") -> list[str]:
    """Renombra los .csv extraídos cuyo nombre contenga `palabra` a *.csv_origin."""
    nuevos: list[str] = []
    for f in ficheros:
        nombre = os.path.basename(f).lower()
        if palabra in nombre and nombre.endswith(".csv"):
            ruta = os.path.join(destino, f)
            os.replace(ruta, ruta + "_origin")  # sobrescribe si ya existía
            nuevos.append(f + "_origin")
            print(f"Renombrado {f} -> {f}_origin", file=sys.stderr)
    return nuevos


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
    p.add_argument("sql", nargs="?", help="Fichero .sql (por defecto, el único .sql extraído del zip)")
    p.add_argument("-e", "--entrada", default="entrada", help="Carpeta con el .zip de entrada")
    p.add_argument("-o", "--salida", default="salida/resultado.csv")
    p.add_argument("-s", "--separador", default=";")
    a = p.parse_args()
    carpeta_salida = os.path.dirname(a.salida) or "."
    extraidos = extraer_zips(a.entrada, carpeta_salida)
    renombrar_origin(carpeta_salida, extraidos)
    ruta_sql = a.sql
    if ruta_sql is None:
        sqls = [f for f in extraidos if f.lower().endswith(".sql")]
        if len(sqls) != 1:
            raise SystemExit(f"El zip debe contener un único .sql (hay {len(sqls)}); indícalo como argumento")
        ruta_sql = os.path.join(carpeta_salida, sqls[0])
    n = descargar(ruta_sql, a.salida, a.separador)
    print(f"{n} filas escritas en {a.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
