"""rnecalc - Calculadora de escaleras y rampas segun el Reglamento Nacional de
Edificaciones del Peru (RNE).

Normas de referencia (verificar siempre con la version vigente):
  - Norma A.010 "Condiciones generales de diseno": escaleras.
  - Norma A.120 "Accesibilidad": pendientes maximas de rampas.

Todas las medidas se expresan en metros.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field

__version__ = "0.1.0"

# ---------------------------------------------------------------------------
# Parametros normativos (editables si cambia la norma)
# ---------------------------------------------------------------------------

ESCALERA_CONTRAPASO_MAX = 0.18   # A.010: contrapaso maximo
ESCALERA_PASO_MIN = 0.25         # A.010: paso minimo
ESCALERA_BLONDEL_MIN = 0.60      # A.010: 2 contrapasos + 1 paso >= 0.60
ESCALERA_BLONDEL_MAX = 0.64      # A.010: 2 contrapasos + 1 paso <= 0.64
ESCALERA_PASOS_POR_TRAMO_MAX = 17  # A.010: pasos continuos sin descanso

# A.120: (diferencia de nivel maxima en m, pendiente maxima en %)
RAMPA_TABLA_A120 = (
    (0.25, 12.0),
    (0.75, 10.0),
    (1.20, 8.0),
    (1.80, 6.0),
    (2.00, 4.0),
    (math.inf, 2.0),
)
RAMPA_ANCHO_MIN = 0.90  # A.120: ancho libre minimo entre muros


# ---------------------------------------------------------------------------
# Escaleras
# ---------------------------------------------------------------------------

@dataclass
class ResultadoEscalera:
    altura: float
    contrapasos: int
    contrapaso: float
    paso: float
    blondel: float
    tramos: int
    longitud_horizontal: float
    cumple: bool
    observaciones: list[str] = field(default_factory=list)

    def resumen(self) -> str:
        estado = "CUMPLE" if self.cumple else "NO CUMPLE"
        lineas = [
            f"Escalera para salvar {self.altura:.2f} m  ->  {estado}",
            f"  Contrapasos: {self.contrapasos} de {self.contrapaso * 100:.1f} cm",
            f"  Pasos: {self.contrapasos - 1} de {self.paso * 100:.1f} cm",
            f"  2c + p = {self.blondel * 100:.1f} cm",
            f"  Tramos minimos: {self.tramos}",
            f"  Desarrollo horizontal (sin descansos): {self.longitud_horizontal:.2f} m",
        ]
        lineas += [f"  ! {o}" for o in self.observaciones]
        return "\n".join(lineas)


def verificar_escalera(contrapaso: float, paso: float) -> list[str]:
    """Devuelve la lista de incumplimientos de un peldano (vacia si cumple)."""
    errores = []
    if contrapaso > ESCALERA_CONTRAPASO_MAX + 1e-9:
        errores.append(
            f"Contrapaso {contrapaso * 100:.1f} cm supera el maximo de "
            f"{ESCALERA_CONTRAPASO_MAX * 100:.0f} cm"
        )
    if paso < ESCALERA_PASO_MIN - 1e-9:
        errores.append(
            f"Paso {paso * 100:.1f} cm es menor al minimo de "
            f"{ESCALERA_PASO_MIN * 100:.0f} cm"
        )
    blondel = 2 * contrapaso + paso
    if not (ESCALERA_BLONDEL_MIN - 1e-9 <= blondel <= ESCALERA_BLONDEL_MAX + 1e-9):
        errores.append(
            f"2c + p = {blondel * 100:.1f} cm fuera del rango "
            f"{ESCALERA_BLONDEL_MIN * 100:.0f}-{ESCALERA_BLONDEL_MAX * 100:.0f} cm"
        )
    return errores


def calcular_escalera(altura: float, paso: float | None = None) -> ResultadoEscalera:
    """Disena una escalera recta para salvar `altura` metros.

    Elige el menor numero de contrapasos que respeta el contrapaso maximo y,
    si no se indica `paso`, calcula el paso que deja 2c + p lo mas cerca
    posible de 0.62 m (centro del rango normativo) sin bajar del minimo.
    """
    if altura <= 0:
        raise ValueError("La altura debe ser mayor que cero")

    n = math.ceil(round(altura / ESCALERA_CONTRAPASO_MAX, 9))
    contrapaso = altura / n

    if paso is None:
        objetivo = (ESCALERA_BLONDEL_MIN + ESCALERA_BLONDEL_MAX) / 2
        paso = max(ESCALERA_PASO_MIN, round(objetivo - 2 * contrapaso, 3))
        # Si el paso minimo empuja 2c+p fuera de rango, se informa en observaciones.

    observaciones = verificar_escalera(contrapaso, paso)
    pasos = n - 1
    tramos = max(1, math.ceil(pasos / ESCALERA_PASOS_POR_TRAMO_MAX))
    if tramos > 1:
        observaciones.append(
            f"Requiere {tramos - 1} descanso(s): maximo "
            f"{ESCALERA_PASOS_POR_TRAMO_MAX} pasos por tramo"
        )

    return ResultadoEscalera(
        altura=altura,
        contrapasos=n,
        contrapaso=contrapaso,
        paso=paso,
        blondel=2 * contrapaso + paso,
        tramos=tramos,
        longitud_horizontal=pasos * paso,
        cumple=not any("supera" in o or "menor" in o or "fuera" in o for o in observaciones),
        observaciones=observaciones,
    )


# ---------------------------------------------------------------------------
# Rampas
# ---------------------------------------------------------------------------

@dataclass
class ResultadoRampa:
    diferencia_nivel: float
    pendiente_max: float
    longitud_min: float
    cumple: bool | None = None
    pendiente_propuesta: float | None = None
    observaciones: list[str] = field(default_factory=list)

    def resumen(self) -> str:
        lineas = [
            f"Rampa para salvar {self.diferencia_nivel:.2f} m",
            f"  Pendiente maxima (A.120): {self.pendiente_max:g} %",
            f"  Longitud horizontal minima: {self.longitud_min:.2f} m",
        ]
        if self.pendiente_propuesta is not None:
            estado = "CUMPLE" if self.cumple else "NO CUMPLE"
            lineas.append(f"  Pendiente propuesta {self.pendiente_propuesta:g} %  ->  {estado}")
        lineas += [f"  ! {o}" for o in self.observaciones]
        return "\n".join(lineas)


def pendiente_maxima_rampa(diferencia_nivel: float) -> float:
    """Pendiente maxima (%) permitida por la tabla de la Norma A.120."""
    if diferencia_nivel <= 0:
        raise ValueError("La diferencia de nivel debe ser mayor que cero")
    for limite, pendiente in RAMPA_TABLA_A120:
        if diferencia_nivel <= limite + 1e-9:
            return pendiente
    raise AssertionError("tabla incompleta")  # pragma: no cover


def calcular_rampa(
    diferencia_nivel: float,
    pendiente: float | None = None,
    ancho: float | None = None,
) -> ResultadoRampa:
    """Calcula la longitud minima de una rampa y verifica una pendiente propuesta."""
    pmax = pendiente_maxima_rampa(diferencia_nivel)
    resultado = ResultadoRampa(
        diferencia_nivel=diferencia_nivel,
        pendiente_max=pmax,
        longitud_min=diferencia_nivel / (pmax / 100),
    )
    if pendiente is not None:
        resultado.pendiente_propuesta = pendiente
        resultado.cumple = pendiente <= pmax + 1e-9
        if not resultado.cumple:
            resultado.observaciones.append(
                f"La pendiente {pendiente:g} % supera el maximo de {pmax:g} %"
            )
    if ancho is not None and ancho < RAMPA_ANCHO_MIN - 1e-9:
        resultado.cumple = False
        resultado.observaciones.append(
            f"Ancho {ancho:.2f} m menor al minimo de {RAMPA_ANCHO_MIN:.2f} m"
        )
    return resultado


# ---------------------------------------------------------------------------
# Linea de comandos
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rnecalc",
        description="Calculadora de escaleras y rampas segun el RNE (Peru).",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="comando", required=True)

    pe = sub.add_parser("escalera", help="Disenar una escalera recta")
    pe.add_argument("altura", type=float, help="Altura a salvar en metros")
    pe.add_argument("--paso", type=float, help="Paso deseado en metros")

    pr = sub.add_parser("rampa", help="Calcular una rampa accesible")
    pr.add_argument("desnivel", type=float, help="Diferencia de nivel en metros")
    pr.add_argument("--pendiente", type=float, help="Pendiente propuesta en %%")
    pr.add_argument("--ancho", type=float, help="Ancho libre en metros")

    args = parser.parse_args(argv)
    if args.comando == "escalera":
        r = calcular_escalera(args.altura, args.paso)
    else:
        r = calcular_rampa(args.desnivel, args.pendiente, args.ancho)
    print(r.resumen())
    return 0 if r.cumple is not False else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
