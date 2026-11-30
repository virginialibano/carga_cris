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
    with open(ruta_log, "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {ruta}: {len(repetidos)} PERSONA_ID repetidos\n")
        for valor, lineas in repetidos.items():
            log.write(f"PERSONA_ID={valor}: líneas {lineas}; se conserva la {lineas[0]}, "
                      f"se borran {lineas[1:]}\n")
    return repetidos


def _leer(ruta: str, separador: str) -> tuple[list[str], list[list[str]]]:
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.reader(f, delimiter=separador)
        cabecera = next(lector, [])
        return cabecera, [fila for fila in lector if fila]


def anadir_faltantes(
    ruta: str, ruta_origin: str, ruta_log: str, sep: str = ";", sep_origin: str = ","
) -> list[str]:
    """Añade a `ruta` las filas de `ruta_origin` cuyo primer campo (PERSONA_ID) no está en `ruta`.

    Las cabeceras deben coincidir sin distinguir mayúsculas. Las filas añadidas pasan GENERO y
    ROL a minúsculas, que es como los escribe `ruta`. Devuelve los PERSONA_ID añadidos.
    """
    cab, filas = _leer(ruta, sep)
    cab_o, filas_o = _leer(ruta_origin, sep_origin)
    if [c.lower() for c in cab] != [c.lower() for c in cab_o]:
        raise SystemExit("Las cabeceras de ambos ficheros no coinciden; no se añade nada")
    existentes = {f[0] for f in filas}
    bajar = [i for i, c in enumerate(cab) if c.upper() in ("GENERO", "ROL")]
    nuevas: list[list[str]] = []
    for fila in filas_o:
        if fila[0] not in existentes:
            existentes.add(fila[0])  # si el origin repite el id, solo se añade una vez
            nuevas.append([v.lower() if i in bajar else v for i, v in enumerate(fila)])
    if nuevas:
        with open(ruta, "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f, delimiter=sep).writerows(nuevas)
    with open(ruta_log, "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {ruta_origin} -> {ruta}: "
                  f"{len(nuevas)} PERSONA_ID añadidos: {[f[0] for f in nuevas]}\n")
    return [f[0] for f in nuevas]


def eliminar_personas_inexistentes(
    ruta: str, ruta_personas: str, ruta_log: str, sep: str = ";"
) -> list[tuple[int, str]]:
    """Borra de `ruta` las filas cuyo PERSONA_ID no está en `ruta_personas`.

    Devuelve [(nº de línea, PERSONA_ID)] de las filas borradas (la cabecera es la línea 1).
    """
    _, personas = _leer(ruta_personas, sep)
    validos = {f[0] for f in personas}
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.reader(f, delimiter=sep)
        cabecera = next(lector, [])
        try:
            col = [c.upper() for c in cabecera].index("PERSONA_ID")
        except ValueError:
            raise SystemExit(f"{ruta}: no tiene columna PERSONA_ID")
        conservadas: list[list[str]] = []
        borradas: list[tuple[int, str]] = []
        for fila in lector:
            if not fila:
                continue
            if fila[col] in validos:
                conservadas.append(fila)
            else:
                borradas.append((lector.line_num, fila[col]))
    if borradas:
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=sep)
            w.writerow(cabecera)
            w.writerows(conservadas)
    with open(ruta_log, "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {ruta}: {len(borradas)} filas borradas por "
                  f"PERSONA_ID inexistente en {ruta_personas}\n")
        for linea, valor in borradas:
            log.write(f"  línea {linea}: PERSONA_ID={valor}\n")
    return borradas


def eliminar_fecha_fin_anterior(ruta: str, ruta_log: str, sep: str = ";") -> list[tuple[int, list[str]]]:
    """Borra de `ruta` las filas con FECHA_FIN < FECHA_INICIO (ambas informadas, formato AAAA-MM-DD).

    Devuelve [(nº de línea, fila)] de las borradas (la cabecera es la línea 1).
    """
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.reader(f, delimiter=sep)
        cabecera = next(lector, [])
        mayus = [c.upper() for c in cabecera]
        try:
            ini, fin = mayus.index("FECHA_INICIO"), mayus.index("FECHA_FIN")
        except ValueError:
            raise SystemExit(f"{ruta}: faltan las columnas FECHA_INICIO y FECHA_FIN")
        conservadas: list[list[str]] = []
        borradas: list[tuple[int, list[str]]] = []
        for fila in lector:
            if not fila:
                continue
            if fila[ini] and fila[fin] and fila[fin] < fila[ini]:  # fechas ISO: comparan como texto
                borradas.append((lector.line_num, fila))
            else:
                conservadas.append(fila)
    if borradas:
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=sep)
            w.writerow(cabecera)
            w.writerows(conservadas)
    with open(ruta_log, "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {ruta}: {len(borradas)} filas borradas por "
                  f"FECHA_FIN < FECHA_INICIO\n")
        for linea, fila in borradas:
            log.write(f"  línea {linea}: {sep.join(fila)}\n")
    return borradas


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", nargs="?", default="salida/personas.csv")
    p.add_argument("--origin", default="salida/personas.csv_origin")
    p.add_argument("--log", default="salida/resultado_carga_cris.log")
    p.add_argument("-s", "--separador", default=";")
    p.add_argument("--sep-origin", default=",")
    a = p.parse_args()
    repetidos = deduplicar_primer_campo(a.csv, a.log, a.separador)
    borradas = sum(len(v) - 1 for v in repetidos.values())
    print(f"{a.csv}: {len(repetidos)} PERSONA_ID repetidos, {borradas} líneas borradas (log: {a.log})")
    añadidos = anadir_faltantes(a.csv, a.origin, a.log, a.separador, a.sep_origin)
    print(f"{a.csv}: {len(añadidos)} PERSONA_ID de {a.origin} añadidos {añadidos}")
    carpeta = os.path.dirname(a.csv) or "."
    for nombre in ("grupos_personas.csv", "unidades_personas.csv"):
        borradas = eliminar_personas_inexistentes(
            os.path.join(carpeta, nombre), a.csv, a.log, a.separador
        )
        print(f"{nombre}: {len(borradas)} filas borradas, PERSONA_ID {sorted({v for _, v in borradas})}")
    fechas = eliminar_fecha_fin_anterior(os.path.join(carpeta, "unidades_personas.csv"), a.log, a.separador)
    print(f"unidades_personas.csv: {len(fechas)} filas borradas con FECHA_FIN < FECHA_INICIO")
    for linea, fila in fechas:
        print(f"  línea {linea}: {a.separador.join(fila)}")


if __name__ == "__main__":
    main()
