import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)
import pyarrow.parquet as pq, pandas as pd, numpy as np, glob
cols=["snapshot_datetime","detector_id","intensity","latitude","longitude"]
def cargar():
    fs=sorted(glob.glob("espires_VLC2/year=*/month=*/*.parquet"))
    out=[]
    for f in fs:
        d=pq.read_table(f,columns=cols).to_pandas()
        d=d[d.detector_id.fillna("")!=""]
        d["t"]=pd.to_datetime(d.snapshot_datetime).dt.floor("h")
        d["intensidad"]=pd.to_numeric(d.intensity,errors="coerce").astype(float)
        d.loc[d.intensidad<0,"intensidad"]=np.nan
        out.append(d[["t","detector_id","intensidad","latitude","longitude"]])
    d=pd.concat(out,ignore_index=True)
    # media horaria por sensor (la espira da intensidad horaria; quitamos duplicados de snapshots)
    h=d.groupby(["detector_id","t"],as_index=False).intensidad.mean()
    geo=d.dropna(subset=["latitude"]).drop_duplicates("detector_id")[["detector_id","latitude","longitude"]]
    return h, geo
if __name__=="__main__":
    h,geo=cargar()
    h.to_parquet("horario.parquet"); geo.to_parquet("sensores.parquet")
    c=h.dropna().groupby(h.t.dt.date).agg(sensores=("detector_id","nunique"),filas=("intensidad","size"))
    print(c.to_string())
