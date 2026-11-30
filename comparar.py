"""Procesos de comparación entre los CSV generados y sus .csv_origin."""
import argparse
import csv
import os
from datetime import datetime


def deduplicar_primer_campo(
    ruta: str, ruta_log: str, separador: str = ";"
) -> dict[str, list[int]]:
    """Deja una sola línea (la primera) por cada valor del primer campo (PERSONA_ID).

    Reescribe `ruta` y anota en `ruta_log` cada duplicado detectado y las líneas borradas.
    Devuelve {valor: [nº de línea, ...]} de los repetidos (la cabecera es la línea 1).
    """
    vistos: dict[str, list[int]] = {}
    conservadas: list[list[str]] = []
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.reader(f, delimiter=separador)
        cabecera = next(lector, [])
        for fila in lector:
            if not fila:
                continue
            lineas = vistos.setdefault(fila[0], [])
            lineas.append(lector.line_num)
            if len(lineas) == 1:
                conservadas.append(fila)
    repetidos = {k: v for k, v in vistos.items() if len(v) > 1}

    if repetidos:
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=separador)
            w.writerow(cabecera)
            w.writerows(conservadas)
    os.makedirs(os.path.dirname(ruta_log) or ".", exist_ok=True)
    with open(ruta_log, "w", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {ruta}: {len(repetidos)} PERSONA_ID repetidos\n")
        for valor, lineas in repetidos.items():
            log.write(f"PERSONA_ID={valor}: líneas {lineas}; se conserva la {lineas[0]}, "
                      f"se borran {lineas[1:]}\n")
    return repetidos


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", nargs="?", default="salida/personas.csv")
    p.add_argument("--log", default="salida/duplicados_personas.log")
    p.add_argument("-s", "--separador", default=";")
    a = p.parse_args()
    repetidos = deduplicar_primer_campo(a.csv, a.log, a.separador)
    borradas = sum(len(v) - 1 for v in repetidos.values())
    print(f"{a.csv}: {len(repetidos)} PERSONA_ID repetidos, {borradas} líneas borradas (log: {a.log})")


if __name__ == "__main__":
    main()
