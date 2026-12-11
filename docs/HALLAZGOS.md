# Calidad de los datos y decisiones

Registro de lo que encontramos en los datos abiertos y cómo lo resolvimos.

## 1. Huecos en las fechas clave
| Año | Semana grande (15-19 marzo) | Estado |
|---|---|---|
| 2023 | Completa | ✅ Única semana grande completa → conjunto de prueba principal |
| 2024 | Datos hasta el 16 de marzo; no hay archivos del 18 al 20 | ⚠️ Parcial |
| 2025 | 16-19 de marzo sin intensidad (campo vacío también en el CSV original) | ❌ |

## 2. Datos "congelados"
Algunos periodos repiten exactamente los mismos valores en todas las horas, porque la exportación del Ayuntamiento se quedó parada:
- **12-15 de marzo de 2025:** todos los sensores repiten los valores del 28 de febrero de 2025 (la "fecha de actualización" lo confirma).
- **9-11 de marzo de 2024:** la suma horaria de la ciudad apenas varía (desviación < 0,5 %).

**Regla de limpieza** (en `modelo_v2.py`): se eliminan los días con menos de 20 horas de datos o con una variación horaria de la ciudad por debajo del 5 % de la media. Con los datos limpios, el modelo v1 obtiene un 23,5 % de error en la prueba de Fallas 2024.

## 3. Estructura de los archivos
- Cada archivo Parquet es un "archivo diario" que puede contener varios días de snapshots (`archive_date` ≠ `snapshot_datetime`).
- En parte de 2025 las filas con intensidad no tienen `detector_id` ni coordenadas, así que no se pueden geolocalizar.
- `-1` = dato faltante.
- La intensidad (`ih`) es horaria aunque los snapshots sean cada 15 min, así que se agrega por hora.

## 4. Decisiones del modelo
- **Línea base honesta:** "tráfico igual que un día normal" (mediana por sensor, tipo de día y hora en días sin Fallas, festivos ni Semana Santa).
- **Validación sin fugas:** la semana evaluada nunca entra en el entrenamiento.
- **v2 vs v1:** añadir meteorología y distancia al acto en curso no mejoró, porque con una sola semana grande completa el modelo no tiene suficientes ejemplos de ofrenda o cremà. Siguiente paso: el estado del tráfico por tramos (2022-2025) como fuente adicional.
