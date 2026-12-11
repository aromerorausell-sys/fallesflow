"""Exporta los datos ligeros que usa la web (docs/data/)."""
import pandas as pd, numpy as np, json, glob, pyarrow.parquet as pq
from nombres import arreglar
# geometría de tramos
d=pd.concat([pq.read_table(f,columns=["segment_id","segment_name","geo_shape"]).to_pandas() for f in glob.glob("estat_trafic_VLC/year=*/month=*/*.parquet")]).drop_duplicates("segment_id")
p=pd.read_csv("resultados/prediccion_cortes_2027.csv",parse_dates=["t"])
p["segment_id"]=p.segment_id.astype(str); d["segment_id"]=d.segment_id.astype(str)
# zona por tramo (misma regla que resumen_2027.py)
Z={"Plaza del Ayuntamiento":(39.4699,-0.3763),"Ciutat Vella / Pl. de la Virgen":(39.4765,-0.3752),"Russafa":(39.4625,-0.3740),
   "Eixample / Gran Vía":(39.4660,-0.3680),"Alameda / Monteolivete":(39.4640,-0.3590),"Extramurs / Abastos":(39.4700,-0.3880),
   "Pla del Real / Blasco Ibáñez":(39.4770,-0.3560),"Campanar / Pérez Galdós":(39.4800,-0.3930)}
def dist(lat,lon,q):
    R=6371000;p1,p2=np.radians(q[0]),np.radians(lat);dphi=p2-p1;dl=np.radians(lon-q[1])
    a=np.sin(dphi/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2;return 2*R*np.arcsin(np.sqrt(a))
s=p.drop_duplicates("segment_id")[["segment_id","segment_name","latitude","longitude","corte_normal"]].copy()
D=np.column_stack([dist(s.latitude.values,s.longitude.values,q) for q in Z.values()])
s["zona"]=np.where(D.min(1)<1200,np.array(list(Z))[D.argmin(1)],"Resto de la ciudad")
horas=pd.date_range("2027-03-15","2027-03-19 23:00",freq="h")
P=p.pivot_table(index="segment_id",columns="t",values="prob_corte").reindex(columns=horas)
feats=[]; probs={}
for _,r in s.iterrows():
    g=d[d.segment_id==r.segment_id]
    if not len(g) or not isinstance(g.geo_shape.iloc[0],str) or not g.geo_shape.iloc[0].startswith("{"): continue
    geom=json.loads(g.geo_shape.iloc[0])
    geom["coordinates"]=[[round(x,5),round(y,5)] for x,y in geom["coordinates"]] if geom["type"]=="LineString" else geom["coordinates"]
    feats.append({"type":"Feature","geometry":geom,"properties":{"id":r.segment_id,"nombre":r.segment_name,"zona":r.zona,"habitual":round(float(r.corte_normal),2)}})
    probs[r.segment_id]=[int(round(v*100)) for v in P.loc[r.segment_id].fillna(0).values]
json.dump({"type":"FeatureCollection","features":feats},open("web_data/tramos.geojson","w"),ensure_ascii=False,separators=(",",":"))
json.dump({"inicio":"2027-03-15T00:00","horas":len(horas),"prob":probs,"zonas":Z},open("web_data/prediccion_2027.json","w"),ensure_ascii=False,separators=(",",":"))
import shutil; shutil.copy("fallas_2026.geojson","web_data/fallas.geojson")
print("tramos:",len(feats),"| tipos:",pd.Series([f["geometry"]["type"] for f in feats]).value_counts().to_dict())
import os; print({f:round(os.path.getsize("web_data/"+f)/1024) for f in os.listdir("web_data")},"KB")
