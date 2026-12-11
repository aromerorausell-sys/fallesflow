import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)
import pyarrow.parquet as pq, pandas as pd, numpy as np, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
cols=["snapshot_datetime","detector_id","intensity","latitude","longitude"]
def load(f, dia):
    d=pq.read_table(f,columns=cols).to_pandas()
    d=d[(d.detector_id.fillna("")!="")]
    d["t"]=pd.to_datetime(d.snapshot_datetime).dt.floor("15min")
    d=d[d.t.dt.normalize()==pd.Timestamp(dia)]
    d["intensidad"]=pd.to_numeric(d.intensity,errors="coerce").astype(float)
    d.loc[d.intensidad<0,"intensidad"]=np.nan
    return d
fal=load("espires_VLC2/year=2024/month=03/espires_VLC2_2024-03-17.parquet","2024-03-16")
nor=load("espires_VLC2/year=2024/month=02/espires_VLC2_2024-02-18.parquet","2024-02-17")
print("snapshots fallas/normal:",fal.t.nunique(),nor.t.nunique(),"| sensores:",fal.detector_id.nunique(),nor.detector_id.nunique())
print("faltantes fallas/normal: %.1f%% / %.1f%%"%(fal.intensidad.isna().mean()*100,nor.intensidad.isna().mean()*100))
sens=pd.concat([fal,nor]).dropna(subset=["latitude"]).drop_duplicates("detector_id")[["detector_id","latitude","longitude"]]
P=(39.4699,-0.3763)
def dist(lat,lon):
    R=6371000;p1,p2=np.radians(P[0]),np.radians(lat);dphi=p2-p1;dl=np.radians(lon-P[1])
    a=np.sin(dphi/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2;return 2*R*np.arcsin(np.sqrt(a))
sens["dist"]=dist(sens.latitude,sens.longitude)
# sensores válidos en ambos días
ok=set(fal.dropna(subset=["intensidad"]).detector_id)&set(nor.dropna(subset=["intensidad"]).detector_id)
sens=sens[sens.detector_id.isin(ok)]
def curva(d,ids): 
    x=d[d.detector_id.isin(ids)]; x["h"]=x.t.dt.hour+x.t.dt.minute/60; return x.groupby("h").intensidad.mean()
res={}
for nombre,radio in [("centro_800m",800),("ciudad",1e9)]:
    ids=set(sens[sens.dist<=radio].detector_id); cf,cn=curva(fal,ids),curva(nor,ids)
    res[nombre]={"n_sensores":len(ids)}
    for fr,(a,b) in {"manana_8_11":(8,11),"mascleta_13_15":(13,15),"tarde_17_20":(17,20),"noche_21_24":(21,24),"madrugada_0_6":(0,6),"dia_completo":(0,24)}.items():
        n=cn[(cn.index>=a)&(cn.index<b)].mean(); f=cf[(cf.index>=a)&(cf.index<b)].mean()
        res[nombre][fr]={"normal":round(n,1),"fallas":round(f,1),"cambio_pct":round((f/n-1)*100,1)}
    if nombre=="centro_800m":
        fig,ax=plt.subplots(figsize=(12,5.5))
        ax.plot(cn.index,cn.values,lw=2.2,color="#4C78A8",label="Sábado normal (17 feb 2024)")
        ax.plot(cf.index,cf.values,lw=2.2,color="#E4572E",label="Sábado de Fallas (16 mar 2024)")
        ax.axvspan(14,14.25,color="#E4572E",alpha=.15); ax.text(14.3,ax.get_ylim()[1]*.93,"Mascletà 14:00",color="#E4572E")
        ax.set_xticks(range(0,25,2)); ax.set_xlim(0,24); ax.set_xlabel("Hora"); ax.set_ylabel("Vehículos/hora (media por sensor)")
        ax.set_title(f"Tráfico a menos de 800 m de la Plaza del Ayuntamiento ({len(ids)} sensores)",loc="left",fontsize=13)
        ax.grid(alpha=.25); ax.legend(frameon=False); 
        for s in ["top","right"]: ax.spines[s].set_visible(False)
        fig.text(.01,.01,"Fuente: Ajuntament de València, datos abiertos (CC-BY 4.0) · FallesFlow",fontsize=8,color="gray")
        plt.tight_layout(); plt.savefig("resultados/curva_normal_vs_fallas_2024.png",dpi=200)
# cambio por sensor 13:30-14:30 y día completo
def media(d,a,b):
    h=d.t.dt.hour+d.t.dt.minute/60; return d[(h>=a)&(h<b)].groupby("detector_id").intensidad.mean()
s=sens.set_index("detector_id")
s["cambio_14h"]=(media(fal,13.5,14.5)/media(nor,13.5,14.5)-1)
s["cambio_dia"]=(media(fal,0,24)/media(nor,0,24)-1)
s=s.replace([np.inf,-np.inf],np.nan)
s.reset_index().to_csv("resultados/cambio_por_sensor_2024.csv",index=False)
anillos=[(0,500),(500,1000),(1000,2000),(2000,4000),(4000,1e9)]
res["por_distancia_14h"]={f"{a}-{int(b) if b<1e9 else 'mas'}m":round(s[(s.dist>=a)&(s.dist<b)].cambio_14h.median()*100,1) for a,b in anillos}
res["por_distancia_dia"]={f"{a}-{int(b) if b<1e9 else 'mas'}m":round(s[(s.dist>=a)&(s.dist<b)].cambio_dia.median()*100,1) for a,b in anillos}
top=s.dropna(subset=["cambio_14h"]).sort_values("cambio_14h")
res["mas_bajada_14h"]=top.head(5)[["dist","cambio_14h"]].round(2).reset_index().values.tolist()
res["mas_subida_14h"]=top.tail(5)[["dist","cambio_14h"]].round(2).reset_index().values.tolist()
json.dump(res,open("resultados/cifras_fase1_2024.json","w"),indent=1,ensure_ascii=False)
print(json.dumps(res,indent=1,ensure_ascii=False))
