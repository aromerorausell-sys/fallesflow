"""Resume la predicción de cortes de Fallas 2027: calles cortadas por hora, calles más afectadas y concentración por zona."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)

import pandas as pd, numpy as np, json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as md
g=pd.read_csv("resultados/prediccion_cortes_2027.csv",parse_dates=["t"])
v=pd.read_parquet("resultados/val_cortes_2024.parquet")
DIAS={15:"Lun 15 · Plantà",16:"Mar 16",17:"Mié 17 · Ofrenda",18:"Jue 18 · Ofrenda + Nit del Foc",19:"Vie 19 · Cremà"}
# zonas: punto de referencia más cercano (si está a < 1,2 km)
Z={"Plaza del Ayuntamiento":(39.4699,-0.3763),"Ciutat Vella / Pl. de la Virgen":(39.4765,-0.3752),"Russafa":(39.4625,-0.3740),
   "Eixample / Gran Vía":(39.4660,-0.3680),"Alameda / Monteolivete":(39.4640,-0.3590),"Extramurs / Abastos":(39.4700,-0.3880),
   "Pla del Real / Blasco Ibáñez":(39.4770,-0.3560),"Campanar / Pérez Galdós":(39.4800,-0.3930)}
def dist(lat,lon,p):
    R=6371000;p1,p2=np.radians(p[0]),np.radians(lat);dphi=p2-p1;dl=np.radians(lon-p[1])
    a=np.sin(dphi/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2;return 2*R*np.arcsin(np.sqrt(a))
seg=g.drop_duplicates("segment_id")[["segment_id","latitude","longitude"]].copy()
D=np.column_stack([dist(seg.latitude.values,seg.longitude.values,p) for p in Z.values()])
seg["zona"]=np.where(D.min(1)<1200,np.array(list(Z))[D.argmin(1)],"Resto de la ciudad")
g=g.merge(seg[["segment_id","zona"]],on="segment_id")
g["dia"]=g.t.dt.day; g["hora"]=g.t.dt.hour
out={"aviso":"Predicción de tramos cortados (estado del tráfico del Ajuntament). Se usa como indicador indirecto de concentración de gente a pie; no hay datos directos de personas.","por_dia":{}}
for d,nom in DIAS.items():
    x=g[g.dia==d]; porh=x.groupby("hora").prob_corte.sum()
    pico=int(porh.idxmax())
    xx=x[x.hora.between(pico-1,pico+1)].groupby("segment_name")[["prob_corte","corte_normal"]].mean()
    xx=xx[xx.prob_corte>=0.5]; xx["extra"]=xx.prob_corte-xx.corte_normal
    top=xx.sort_values("extra",ascending=False).head(10).prob_corte   # cortes propios de Fallas (no habituales)
    zonas=x[x.hora.between(10,23)].groupby("zona").prob_corte.mean().mul(100).round(0).sort_values(ascending=False)
    out["por_dia"][nom]={"calles_cortadas_esperadas_pico":int(round(porh.max())),"hora_pico":f"{pico:02d}:00",
        "calles_cortadas_media_10_23h":int(round(porh.loc[10:23].mean())),
        "calles_mas_probables_en_el_pico":[f"{n} ({p:.0%})" for n,p in top.items()],
        "indice_concentracion_por_zona_10_23h":zonas.to_dict()}
json.dump(out,open("resultados/resumen_fallas_2027.json","w"),indent=1,ensure_ascii=False)
print(json.dumps({k:{kk:vv for kk,vv in v_.items() if kk!="indice_concentracion_por_zona_10_23h"} for k,v_ in out["por_dia"].items()},indent=1,ensure_ascii=False))
z=g[g.hora.between(10,23)].pivot_table(index="zona",columns="dia",values="prob_corte",aggfunc="mean").mul(100).round(0)
z.columns=[DIAS[c].split(" · ")[0] for c in z.columns]; z=z.sort_values(z.columns[3],ascending=False)
z.to_csv("resultados/concentracion_zonas_2027.csv"); print(z.to_string())
# --- gráfica 1: validación 2024
vv=v.groupby("t").agg(real=("y","sum"),pred=("p","sum"))
fig,ax=plt.subplots(figsize=(12,4.8))
ax.plot(vv.index,vv.real,color="#1F2933",lw=2.2,label="Calles cortadas (real)")
ax.plot(vv.index,vv.pred,color="#E4572E",lw=2.2,label="Predicción (modelo entrenado solo con 2023)")
ax.set_title("Validación · calles cortadas en la semana grande de Fallas 2024",loc="left",fontsize=13)
ax.set_ylabel("Tramos cortados"); ax.grid(alpha=.25); ax.legend(frameon=False)
ax.xaxis.set_major_formatter(md.DateFormatter("%d/%m %Hh"))
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.text(.01,.01,"Fuente: Ajuntament de València, datos abiertos (CC-BY 4.0) · FallesFlow",fontsize=8,color="gray")
plt.tight_layout(); plt.savefig("resultados/validacion_cortes_2024.png",dpi=200)
# --- gráfica 2: predicción 2027
pp=g.groupby("t").prob_corte.sum()
fig,ax=plt.subplots(figsize=(13,5))
ax.fill_between(pp.index,pp.values,color="#E4572E",alpha=.18); ax.plot(pp.index,pp.values,color="#E4572E",lw=2.2)
for d,nom in DIAS.items():
    ax.axvline(pd.Timestamp(2027,3,d),color="#9AA5B1",lw=.8)
    ax.text(pd.Timestamp(2027,3,d,1),pp.max()*1.04,nom,fontsize=9,color="#3E4C59")
ax.set_ylim(0,pp.max()*1.15); ax.set_ylabel("Calles cortadas previstas")
ax.set_title("FallesFlow · Predicción de calles cortadas, semana grande de Fallas 2027",loc="left",fontsize=13)
ax.xaxis.set_major_locator(md.HourLocator(byhour=[0,12])); ax.xaxis.set_major_formatter(md.DateFormatter("%Hh"))
ax.grid(alpha=.25)
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.text(.01,.01,"Modelo entrenado con Fallas 2023 y 2024 · Fuente: Ajuntament de València (CC-BY 4.0)",fontsize=8,color="gray")
plt.tight_layout(); plt.savefig("resultados/prediccion_cortes_2027.png",dpi=200); print("ok")
