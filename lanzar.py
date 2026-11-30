"""Lanza DescargasCris completo: limpia salida/, descarga y compara."""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))


def limpiar_salida(carpeta: str) -> int:
    """Borra el contenido de `carpeta` (no la carpeta). Devuelve cuántos elementos borró."""
    carpeta = os.path.abspath(carpeta)
    if os.path.dirname(carpeta) != AQUI:  # solo se limpian carpetas directamente bajo el proyecto
        raise SystemExit(f"No se limpia '{carpeta}': debe ser una subcarpeta del proyecto")
    os.makedirs(carpeta, exist_ok=True)
    n = 0
    for nombre in os.listdir(carpeta):
        ruta = os.path.join(carpeta, nombre)
        if os.path.isdir(ruta) and not os.path.islink(ruta):
            shutil.rmtree(ruta)
        else:
            os.remove(ruta)
        n += 1
    return n


def crear_zip(carpeta: str) -> str:
    """Crea en `carpeta` el zip aaaammddhhmm_cargarcris.zip con todos los .csv. Devuelve su ruta."""
    ruta_zip = os.path.join(carpeta, f"{datetime.now():%Y%m%d%H%M}_cargarcris.zip")
    csvs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".csv"))
    if not csvs:
        raise SystemExit(f"No hay ningún .csv en '{carpeta}' para comprimir")
    with zipfile.ZipFile(ruta_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre in csvs:
            z.write(os.path.join(carpeta, nombre), arcname=nombre)
    print(f"{ruta_zip}: {len(csvs)} ficheros .csv", file=sys.stderr)
    return ruta_zip


def ejecutar(script: str) -> None:
    print(f"\n=== {script} ===", file=sys.stderr, flush=True)
    r = subprocess.run([sys.executable, os.path.join(AQUI, script)], cwd=AQUI)
    if r.returncode:
        raise SystemExit(f"{script} terminó con error (código {r.returncode}); se detiene el proceso")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--salida", default="salida", help="Carpeta de salida que se vacía")
    a = p.parse_args()
    n = limpiar_salida(os.path.join(AQUI, a.salida))
    print(f"Borrados {n} elementos de {a.salida}/", file=sys.stderr)
    ejecutar("descargas_cris.py")
    ejecutar("comparar.py")
    crear_zip(os.path.join(AQUI, a.salida))
    print("\nProceso terminado", file=sys.stderr)


if __name__ == "__main__":
    main()
