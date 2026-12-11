"""
Genera data/fallas_calendar.csv: calendario de actos principales de Fallas (Valencia)
para los años con datos (2023-2025) y para 2027 (año que vamos a predecir).

Horarios = referencia habitual de los programas oficiales. Son APROXIMADOS:
verifica cada año con el programa oficial del Ayuntamiento antes de usarlos en el modelo.
"""
from datetime import date, timedelta
import csv
from pathlib import Path

ANYOS = [2023, 2024, 2025, 2027]

# Coordenadas aproximadas (lat, lon) de los puntos clave
ZONAS = {
    "Plaza del Ayuntamiento": (39.4699, -0.3763),
    "Torres de Serranos": (39.4791, -0.3762),
    "Calle de la Paz -> Plaza de la Virgen": (39.4750, -0.3745),
    "Paseo de la Alameda (Monteolivete)": (39.4612, -0.3600),
    "Calle de la Paz -> Porta de la Mar": (39.4730, -0.3715),
    "Toda la ciudad": (39.4699, -0.3763),
}


def ultimo_domingo_febrero(anyo: int) -> date:
    d = date(anyo, 3, 1) - timedelta(days=1)
    while d.weekday() != 6:  # 6 = domingo
        d -= timedelta(days=1)
    return d


def eventos_anyo(anyo: int):
    ev = []
    # (fecha, hora_inicio, hora_fin, evento, zona, intensidad_esperada 1-3)
    ev.append((ultimo_domingo_febrero(anyo), "19:30", "21:00", "Crida", "Torres de Serranos", 2))
    for dia in range(1, 20):
        ev.append((date(anyo, 3, dia), "14:00", "14:15", "Mascletà", "Plaza del Ayuntamiento", 3))
    ev.append((date(anyo, 3, 15), "20:00", "08:00", "Plantà", "Toda la ciudad", 2))
    for dia in (15, 16, 17):
        ev.append((date(anyo, 3, dia), "23:59", "00:30", "Castillo de fuegos", "Paseo de la Alameda (Monteolivete)", 2))
    for dia in (17, 18):
        ev.append((date(anyo, 3, dia), "15:30", "01:00", "Ofrenda de flores", "Calle de la Paz -> Plaza de la Virgen", 3))
    ev.append((date(anyo, 3, 18), "23:59", "00:30", "Nit del Foc", "Paseo de la Alameda (Monteolivete)", 3))
    ev.append((date(anyo, 3, 19), "19:00", "20:30", "Cabalgata del Fuego", "Calle de la Paz -> Porta de la Mar", 2))
    ev.append((date(anyo, 3, 19), "20:00", "21:00", "Cremà fallas infantiles", "Toda la ciudad", 2))
    ev.append((date(anyo, 3, 19), "22:00", "23:59", "Cremà fallas grandes", "Toda la ciudad", 3))
    ev.append((date(anyo, 3, 19), "23:00", "23:59", "Cremà falla del Ayuntamiento", "Plaza del Ayuntamiento", 3))
    return ev


def main():
    out = Path(__file__).resolve().parents[1] / "data" / "fallas_calendar.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anyo", "fecha", "dia_semana", "hora_inicio", "hora_fin", "evento",
                    "zona", "lat", "lon", "intensidad_esperada", "festivo", "nota"])
        dias = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
        for anyo in ANYOS:
            for fecha, hi, hf, evento, zona, inten in eventos_anyo(anyo):
                lat, lon = ZONAS[zona]
                festivo = int(fecha == date(anyo, 3, 19))
                nota = "horario aproximado; verificar con programa oficial"
                if anyo == 2027:
                    nota = "2027: fechas confirmadas, horarios provisionales (programa oficial sale en enero)"
                w.writerow([anyo, fecha.isoformat(), dias[fecha.weekday()], hi, hf, evento,
                            zona, lat, lon, inten, festivo, nota])
    print(f"Calendario guardado en {out}")


if __name__ == "__main__":
    main()
