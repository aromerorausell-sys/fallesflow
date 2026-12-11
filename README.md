# 🔥 FallesFlow: predicción del tráfico en las Fallas de Valencia

> ¿Qué pasa con el tráfico de Valencia durante las Fallas? FallesFlow lo analiza y lo predice con machine learning usando datos abiertos reales del Ayuntamiento de València.

**Estado:** 🚧 Fase 2 · Modelo v1 entrenado y validado · Lanzamiento previsto: **28 de febrero de 2027**

![Validación semana grande 2023](resultados/validacion_semana_grande_2023.png)

---

## Hallazgos principales

Comparando un sábado de Fallas (16/03/2024) con un sábado normal (17/02/2024), 937 sensores:

| | Cambio vs. día normal |
|---|---|
| Sensores a < 500 m de la Plaza del Ayuntamiento, 14:00 (mascletà) | **−100 %** (calles cortadas) |
| Sensores a 500 m - 1 km, 14:00 | −31 % |
| Toda la ciudad, de día (8-20 h) | −18 % a −22 % |
| Toda la ciudad, madrugada (0-6 h) | **+37 %** |

**En Fallas el centro no se colapsa de coches: se vacía, y el tráfico se desplaza a la madrugada.**

![Día normal vs. Fallas](resultados/curva_normal_vs_fallas_2024.png)

## Modelo

Predice los **vehículos por hora de cada sensor** (1.227 espiras) a partir del perfil habitual del sensor, la hora, el tipo de día, el calendario de actos de Fallas y la distancia a cada acto.

- **Algoritmo:** `HistGradientBoostingRegressor` (scikit-learn)
- **Validación:** se entrena sin la semana a evaluar y se prueba con días que el modelo nunca vio

| Prueba | Error FallesFlow | Error "día normal" (línea base) |
|---|---|---|
| Semana grande 2023 · centro (< 1 km) | **46 %** | 74 % |
| Semana grande 2023 · ciudad | **31,5 %** | 39 % |
| Fallas 2024 (1-16 mar) · ciudad | 23,5 % | 23,4 % |

*Error = error absoluto medio ponderado (WAPE).* El modelo aporta valor donde el tráfico cambia de verdad (semana grande, centro). Los días previos con solo mascletà se comportan casi como días normales.

La **v2** (con meteorología y variables de distancia al acto en curso) no mejora la v1: el límite actual son los datos, no el modelo (ver [docs/HALLAZGOS.md](docs/HALLAZGOS.md)).

## Datos

| Fuente | Qué aporta | Licencia |
|---|---|---|
| [valencia-urban-mobility](https://huggingface.co/datasets/femartip/valencia-urban-mobility) | Espiras de tráfico cada 15 min (2023-2024) | CC-BY 4.0 (Ajuntament de València) |
| Mismo dataset, `gva_air_quality` | Temperatura, lluvia y viento por horas | CC-BY (Generalitat Valenciana) |
| `data/fallas_calendar.csv` | Calendario de actos de Fallas (elaboración propia) | — |

*Fuente de datos de movilidad: Ajuntament de València, portal de datos abiertos, CC-BY 4.0.*

## Cómo reproducirlo

```bash
pip install -r requirements.txt
bash scripts/descargar_datos.sh    # ~60 MB, solo los meses necesarios
python src/cargar.py               # datos horarios por sensor
python src/tiempo.py               # meteorología
python src/analisis_fase1.py       # día normal vs. Fallas
python src/modelo.py               # modelo v1 + validación
python src/modelo_v2.py A          # v2, prueba A (semana grande 2023)
```

## Estructura

```
fallesflow/
├── data/fallas_calendar.csv   # actos de Fallas 2023-2025 y 2027
├── scripts/descargar_datos.sh # descarga de datos
├── src/
│   ├── cargar.py              # parquet -> intensidad horaria por sensor
│   ├── tiempo.py              # meteorología horaria
│   ├── features.py            # variables (perfil normal, eventos, distancias)
│   ├── analisis_fase1.py      # exploración
│   ├── modelo.py              # modelo v1
│   ├── modelo_v2.py           # modelo v2 + limpieza de días congelados
│   └── make_calendar.py       # genera el calendario
├── resultados/                # gráficas y métricas
└── docs/HALLAZGOS.md          # calidad de los datos y decisiones
```

## Hoja de ruta
- [x] Fase 1 · Exploración con datos reales
- [x] Fase 2 · Modelo v1 validado
- [ ] Fase 2b · Añadir el estado del tráfico por tramos (fluido/denso/congestionado, 2022-2025)
- [ ] Fase 3 · Producto: "¿a qué hora salgo?" y zonas a evitar
- [ ] Fase 4 · Lanzamiento (28/02/2027) y validación en directo durante Fallas 2027

## Autor
**Alejandro Romero**, estudiante de Ingeniería en Inteligencia Artificial (UPV).
