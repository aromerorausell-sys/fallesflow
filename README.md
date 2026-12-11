# 🔥 FallesFlow: predicción del tráfico en las Fallas de Valencia

> ¿Qué pasa con el tráfico de Valencia durante las Fallas? FallesFlow lo analiza y lo predice con machine learning usando datos abiertos reales del Ayuntamiento de València.

**Estado:** 🚧 Fase 3 · Predicción de cortes para Fallas 2027 lista

**🌐 Web:** https://aromerorausell-sys.github.io/fallesflow/: mapa con calles cortadas hora a hora y rutas a pie para ver fallas. · Lanzamiento previsto: **28 de febrero de 2027**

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

| Día 2027 | Calles cortadas en el pico | Hora pico | Media 10-23 h |
|---|---|---|---|
| Lun 15 · Plantà | 25 | 14:00 (mascletà) | 11 |
| Mar 16 | 42 | 23:00 | 22 |
| Mié 17 · Ofrenda | 66 | 00:00 (noche del 16 al 17) | 43 |
| Jue 18 · Ofrenda + Nit del Foc | 82 | 00:00 (noche del 17 al 18) | 49 |
| Vie 19 · Cremà | **97** | 01:00 (madrugada tras la Nit del Foc) | 58 |

**Índice de concentración por zona** (% de tramos vigilados de la zona que estarán cortados, media 10-23 h):

| Zona | Lun 15 | Mar 16 | Mié 17 | Jue 18 | Vie 19 |
|---|---|---|---|---|---|
| Plaza del Ayuntamiento | 23 | 42 | 79 | 85 | **93** |
| Ciutat Vella / Pl. de la Virgen | 5 | 14 | 42 | 47 | 57 |
| Eixample / Gran Vía | 2 | 17 | 32 | 39 | 50 |
| Russafa | 12 | 15 | 20 | 20 | 27 |
| Alameda / Monteolivete | 9 | 12 | 15 | 17 | 17 |
| Campanar / Pérez Galdós | 0 | 3 | 8 | 11 | 15 |
| Extramurs / Abastos | 0 | 3 | 8 | 9 | 17 |
| Pla del Real / Blasco Ibáñez | 0 | 2 | 5 | 6 | 5 |

El detalle por calle y hora está en [`resultados/prediccion_cortes_2027.csv`](resultados/prediccion_cortes_2027.csv) y las calles más probables de cada día en [`resultados/resumen_fallas_2027.json`](resultados/resumen_fallas_2027.json).

### Verificación del modelo de cortes
**Prueba principal, "deja un día fuera":** se entrena con todos los días menos uno de la semana grande y se predice ese día, repitiéndolo para los 7 días disponibles. Es la mejor estimación del modelo final.

| Día predicho | Recall | Precisión | F1 | Pico real | Pico previsto |
|---|---|---|---|---|---|
| 15/03/2023 | 0,81 | 0,99 | 0,89 | 25 | 21 |
| 17/03/2023 | 0,32 | 0,87 | 0,47 | 81 | 53 |
| 18/03/2023 | 0,79 | 0,99 | 0,88 | 90 | 83 |
| 19/03/2023 | 0,88 | 0,87 | 0,88 | 91 | 86 |
| 15/03/2024 | 0,93 | 0,52 | 0,67 | 22 | 46 |
| 16/03/2024 | 0,40 | 0,92 | 0,56 | 75 | 26 |
| 17/03/2024 (4 h) | 0,86 | 0,72 | 0,79 | 75 | 70 |
| **Global** | **0,67** | **0,87** | **0,76** | AUC 0,98 | error ±12 calles/hora |

- **Validación cruzada entre años:** 2023 → 2024: AUC 0,97, F1 0,55. 2024 → 2023: AUC 0,96, F1 0,62. Estable con distintas semillas (F1 0,56-0,58).
- **Sin fuga de datos:** el "corte habitual" de cada calle se calcula solo con días anteriores al 15 de marzo.
- **Calibrado:** la probabilidad se corrige con una regresión isotónica ajustada sobre las predicciones de la validación.
- **Puntos débiles:** el primer día de ofrenda y la noche del 16, que solo aparecen una vez en los datos. El 16 de 2024 fue sábado y el 16 de 2027 es martes, así que la cifra de ese día es la menos fiable.

![Validación cortes 2024](resultados/validacion_cortes_2024.png)

## 📍 Zona del estudio

- **Ciudad de València**, en un radio de unos **4,4 km alrededor de la Plaza del Ayuntamiento** (lat 39,440-39,500; lon -0,418 a -0,325). Aproximadamente de Benicalap (norte) a Malilla (sur) y de Campanar (oeste) al Cabanyal (este).
- **Calles cortadas:** 367 tramos de la **red principal** que vigila el Ayuntamiento (avenidas, grandes vías, puentes y pasos inferiores): 44 a menos de 1 km de la Plaza, 105 entre 1 y 2 km, 201 entre 2 y 4 km y 17 a más de 4 km.
- **Aforo de coches:** 1.210 espiras en la misma área. Se han quitado 17 con coordenadas erróneas.
- **Qué NO cubre:** las **calles interiores** de Ciutat Vella, Russafa o el Carmen (Caballeros, Cuba, Sueca…), donde están muchas fallas pero el Ayuntamiento no publica su estado. Tampoco las pedanías ni el área metropolitana. Por eso el "índice de concentración" mide la presión sobre las **calles principales** que rodean esas zonas, no la gente dentro de cada falla.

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
| Geoportal València, capa *Falles* | Ubicación y sección de las 345 fallas de 2026 (sin datos personales) | CC-BY 4.0 (Ajuntament de València) |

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
├── docs/                      # web (GitHub Pages): index.html + data/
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
