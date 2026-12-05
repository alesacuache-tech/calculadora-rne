# calculadora-rne

Calculadora libre de **escaleras y rampas** según el **Reglamento Nacional de Edificaciones del Perú (RNE)**, para arquitectos, estudiantes y proyectistas.

### 👉 [Úsala en el navegador, sin instalar nada](https://alesacuache-tech.github.io/calculadora-rne/)

Escribe la altura a salvar y obtén al instante el número de contrapasos, el paso, la verificación de la regla 2c + p y la longitud mínima de una rampa accesible, con las observaciones normativas.

## Qué verifica

**Escaleras (Norma A.010)**

| Parámetro | Valor |
|---|---|
| Contrapaso máximo | 0.18 m |
| Paso mínimo | 0.25 m |
| 2 contrapasos + 1 paso | entre 0.60 y 0.64 m |
| Pasos continuos por tramo | máximo 17 (si hay más, exige descanso) |

**Rampas (Norma A.120)**

| Diferencia de nivel | Pendiente máxima |
|---|---|
| hasta 0.25 m | 12 % |
| 0.26 a 0.75 m | 10 % |
| 0.76 a 1.20 m | 8 % |
| 1.21 a 1.80 m | 6 % |
| 1.81 a 2.00 m | 4 % |
| más de 2.00 m | 2 % |

Ancho libre mínimo de rampa: 0.90 m.

> ⚠️ Herramienta de apoyo al diseño. Verifica siempre con la versión vigente del RNE y la normativa municipal aplicable. Los parámetros están en constantes al inicio de `rnecalc.py` para actualizarlos fácilmente.

## Instalación

```bash
pip install git+https://github.com/alesacuache-tech/calculadora-rne
```

## Uso en la terminal

```bash
rnecalc escalera 2.70
```

```
Escalera para salvar 2.70 m  ->  CUMPLE
  Contrapasos: 15 de 18.0 cm
  Pasos: 14 de 26.0 cm
  2c + p = 62.0 cm
  Tramos minimos: 1
  Desarrollo horizontal (sin descansos): 3.64 m
```

```bash
rnecalc rampa 1.00 --pendiente 10 --ancho 0.90
```

```
Rampa para salvar 1.00 m
  Pendiente maxima (A.120): 8 %
  Longitud horizontal minima: 12.50 m
  Pendiente propuesta 10 %  ->  NO CUMPLE
  ! La pendiente 10 % supera el maximo de 8 %
```

## Uso en Python (Dynamo, Grasshopper, scripts)

```python
from rnecalc import calcular_escalera, calcular_rampa

esc = calcular_escalera(3.60)
print(esc.contrapasos, esc.tramos, esc.cumple)

rampa = calcular_rampa(0.50)
print(rampa.pendiente_max, rampa.longitud_min)
```

## Contribuir

¡Las contribuciones son bienvenidas! Ideas para próximas versiones:

- Ancho de escaleras de evacuación según aforo (A.130)
- Escaleras en caracol y compensadas
- Estacionamientos, servicios higiénicos y dotaciones
- Interfaz web y plugins para Revit / Dynamo / Grasshopper

Abre un *issue* o envía un *pull request*. Para correr las pruebas:

```bash
pip install pytest
pytest
```

## Licencia

MIT
