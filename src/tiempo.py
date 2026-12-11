"""Crea data/tiempo.parquet: media horaria de las estaciones de la GVA en València (temperatura, lluvia, viento, humedad)."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
import pandas as pd, glob
W = pd.concat([pd.read_parquet(f) for f in glob.glob("gva_air_quality/year=*/*.parquet")])
W = W.groupby("datetime")[["temperature", "precipitation", "wind_speed", "relative_humidity"]].mean().astype(float)
W.index.name = "t"
W.to_parquet("tiempo.parquet")
print(f"tiempo.parquet: {len(W)} horas, {W.index.min()} -> {W.index.max()}")
