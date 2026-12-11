# 🔥 FallesFlow: predicción del tráfico en las Fallas de Valencia

> ¿Qué pasa con el tráfico de Valencia durante las Fallas? FallesFlow lo analiza y lo predice con machine learning usando datos abiertos reales del Ayuntamiento de València.

**Estado:** 🚧 Fase 3 · Predicción de cortes para Fallas 2027 lista · Lanzamiento previsto: **28 de febrero de 2027**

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

## 🔮 Predicción Fallas 2027 (15-19 de marzo)

En la semana grande, casi ninguna calle llega a "congestionada" (0,1 % de los tramos). Lo que se dispara son las **calles cortadas**: un ~2 % un día normal frente a un 14-17 % del 17 al 19 de marzo. FallesFlow predice qué calles estarán cortadas cada hora. Lo usamos como **indicador indirecto de concentración de gente a pie**, porque no hay datos directos de personas.

![Predicción 2027](resultados/prediccion_cortes_2027.png)

| Día | Calles cortadas en el pico | Hora pico | Media 10-23 h |
|---|---|---|---|
| Lun 15 · Plantà | 23 | 14:00 | 9 |
| Mar 16 | 24 | 14:00 | 9 |
| Mié 17 · Ofrenda | 42 | 23:00 | 31 |
| Jue 18 · Ofrenda + Nit del Foc | 49 | 23:00 | 39 |
| Vie 19 · Cremà | **87** | 01:00 (madrugada tras la Nit del Foc) | 47 |

**Índice de concentración por zona** (% de calles de la zona cortadas, media 10-23 h):

| Zona | Lun 15 | Mar 16 | Mié 17 | Jue 18 | Vie 19 |
|---|---|---|---|---|---|
| Plaza del Ayuntamiento | 19 | 19 | 80 | 91 | 95 |
| Ciutat Vella / Pl. de la Virgen | 3 | 3 | 33 | 40 | 44 |
| Eixample / Gran Vía | 0 | 1 | 10 | 18 | 34 |
| Russafa | 11 | 11 | 16 | 21 | 28 |
| Extramurs / Abastos | 0 | 0 | 7 | 11 | 13 |
| Alameda / Monteolivete | 9 | 8 | 10 | 10 | 12 |

El detalle por calle y hora está en [`resultados/prediccion_cortes_2027.csv`](resultados/prediccion_cortes_2027.csv) y las calles más probables de cada día en [`resultados/resumen_fallas_2027.json`](resultados/resumen_fallas_2027.json).

**Validación** (entrenado solo con 2023 y probado en la semana grande de 2024, que el modelo no había visto):

| | Precisión | Recall | F1 |
|---|---|---|---|
| **FallesFlow** (AUC 0,94) | 0,48 | **0,69** | **0,56** |
| "Igual que un día normal" | 1,00 | 0,10 | 0,18 |
| "Igual que el mismo día y hora de 2023" | 0,74 | 0,25 | 0,38 |

El modelo acierta bien **qué calles** se cortan, pero afina peor **cuándo**: subestima el pico del sábado noche de 2024. Con solo dos semanas grandes parciales (2023 sin el 16, 2024 solo hasta el 17) es su principal limitación.

![Validación cortes 2024](resultados/validacion_cortes_2024.png)

## Modelo de tráfico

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
python src/cortes.py               # calles cortadas: validación + predicción 2027
python src/resumen_2027.py         # resumen por día y zona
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
│   ├── cortes.py              # modelo de calles cortadas + predicción 2027
│   ├── resumen_2027.py        # resumen por día y zona + gráficas
│   ├── nombres.py             # arregla nombres de calle mal codificados
│   └── make_calendar.py       # genera el calendario
├── resultados/                # gráficas y métricas
└── docs/HALLAZGOS.md          # calidad de los datos y decisiones
```

## Hoja de ruta
- [x] Fase 1 · Exploración con datos reales
- [x] Fase 2 · Modelo v1 validado
- [x] Fase 2b · Modelo de calles cortadas + predicción Fallas 2027
- [ ] Fase 3 · Producto: "¿a qué hora salgo?" y zonas a evitar
- [ ] Fase 4 · Lanzamiento (28/02/2027) y validación en directo durante Fallas 2027

## Autor
**Alejandro Romero**, estudiante de Ingeniería en Inteligencia Artificial (UPV).
