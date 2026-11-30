"""Lanza DescargasCris completo: limpia salida/, descarga y compara."""
import argparse
import os
import shutil
import subprocess
import sys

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
    print("\nProceso terminado", file=sys.stderr)


if __name__ == "__main__":
    main()
