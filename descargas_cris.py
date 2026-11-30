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


EXCLUIDOS_ORIGIN = {"personas_clasificaciones.csv"}  # estos no se renombran


def renombrar_origin(destino: str, ficheros: list[str], palabra: str = "personas") -> list[str]:
    """Renombra los .csv extraídos cuyo nombre contenga `palabra` a *.csv_origin.

    Se exceptúan los de EXCLUIDOS_ORIGIN.
    """
    nuevos: list[str] = []
    for f in ficheros:
        nombre = os.path.basename(f).lower()
        if nombre in EXCLUIDOS_ORIGIN:
            continue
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


def nombre_csv(ruta_sql: str, salida: str) -> str:
    """Nombre (sin extensión) del CSV: el del .csv_origin que le corresponde.

    'grupos-personas.sql' casa con 'grupos_personas.csv_origin'; si no hay ninguno, el del .sql.
    """
    base = os.path.splitext(os.path.basename(ruta_sql))[0]
    for cand in (base, base.replace("-", "_")):
        if os.path.exists(os.path.join(salida, cand + ".csv_origin")):
            return cand
    return base


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sql", nargs="*", help="Ficheros .sql a lanzar (por defecto, todos los de la carpeta --sql)")
    p.add_argument("-e", "--entrada", default="entrada", help="Carpeta con el .zip de entrada")
    p.add_argument("--sql-dir", default="sql", help="Carpeta con los .sql a lanzar")
    p.add_argument("-o", "--salida", default="salida", help="Carpeta de salida (extracción y CSV)")
    p.add_argument("-s", "--separador", default=";")
    a = p.parse_args()
    extraidos = extraer_zips(a.entrada, a.salida)
    renombrar_origin(a.salida, extraidos)
    sqls = a.sql
    if not sqls and os.path.isdir(a.sql_dir):
        sqls = sorted(os.path.join(a.sql_dir, f) for f in os.listdir(a.sql_dir) if f.lower().endswith(".sql"))
    if not sqls:
        raise SystemExit(f"No hay ningún .sql que lanzar (carpeta '{a.sql_dir}')")
    errores = 0
    for ruta_sql in sqls:
        ruta_csv = os.path.join(a.salida, nombre_csv(ruta_sql, a.salida) + ".csv")
        try:
            n = descargar(ruta_sql, ruta_csv, a.separador)
            print(f"{os.path.basename(ruta_sql)}: {n} filas -> {ruta_csv}", file=sys.stderr)
        except Exception as e:  # sigue con los demás y avisa al final
            errores += 1
            print(f"{os.path.basename(ruta_sql)}: ERROR {e}", file=sys.stderr)
    if errores:
        raise SystemExit(f"{errores} de {len(sqls)} consultas fallaron")


if __name__ == "__main__":
    main()
