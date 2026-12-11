"""FallesFlow · Modelo de calles cortadas en la semana grande de Fallas.
Datos: estado del tráfico por tramo (Ajuntament de València, CC-BY 4.0). Código 3/8 = tramo cortado."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)

import glob, json, warnings; warnings.filterwarnings("ignore")
import pandas as pd, numpy as np, pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score

PLAZA=(39.4699,-0.3763); VIRGEN=(39.4765,-0.3752); ALAMEDA=(39.4612,-0.3600)
def dist(lat,lon,p):
    R=6371000;p1,p2=np.radians(p[0]),np.radians(lat);dphi=p2-p1;dl=np.radians(lon-p[1])
    a=np.sin(dphi/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2;return 2*R*np.arcsin(np.sqrt(a))

# ---------- 1. datos: tramo x hora
cols=["snapshot_datetime","segment_id","segment_name","state","latitude","longitude"]
d=pd.concat([pq.read_table(f,columns=cols).to_pandas() for f in glob.glob("estat_trafic_VLC/year=*/month=*/*.parquet")])
d=d.drop_duplicates(["snapshot_datetime","segment_id"])
d["s"]=d.state%5; d=d[d.s!=4]                      # 4 = sin datos
d["t"]=d.snapshot_datetime.dt.floor("h"); d["cortado"]=(d.s==3).astype(float)
h=d.groupby(["segment_id","t"]).agg(cortado=("cortado","mean"),n=("cortado","size")).reset_index()
h=h[h.n>=2]                                         # al menos 2 lecturas en la hora
h["y"]=(h.cortado>=0.5).astype(int)
seg=d.drop_duplicates("segment_id").set_index("segment_id")[["segment_name","latitude","longitude"]]
from nombres import arreglar
seg["segment_name"]=seg.segment_name.map(arreglar).str.title()
print("tramos:",len(seg),"| filas tramo-hora:",len(h))

# ---------- 2. variables
def eventos(df, m_dia, hora):
    dd, hh = m_dia, hora
    return pd.DataFrame({
        "ev_mascleta": ((dd<=19)&hh.isin([13,14])).astype(int),
        "ev_ofrenda": (dd.isin([17,18])&((hh>=15))|(dd.isin([18,19])&(hh<=1))).astype(int),
        "ev_fuegos": ((dd.isin([15,16,17,18])&(hh>=23))|(dd.isin([16,17,18,19])&(hh<=1))).astype(int),
        "ev_crema": ((dd==19)&(hh>=20)).astype(int),
        "ev_planta": (((dd==15)&(hh>=20))|((dd==16)&(hh<=8))).astype(int)}, index=df.index)

def variables(df):
    s=seg.loc[df.segment_id]
    X=pd.DataFrame(index=df.index)
    X["hora"]=df.t.dt.hour.values; X["dia_mes"]=df.t.dt.day.values
    X["dia_semana"]=df.t.dt.weekday.values
    X["fin_de_semana"]=(X.dia_semana>=5).astype(int)
    X["semana_grande"]=X.dia_mes.between(15,19).astype(int)
    X["festivo_19"]=(X.dia_mes==19).astype(int)
    X=X.join(eventos(X,X.dia_mes,X.hora))
    X["lat"]=s.latitude.values; X["lon"]=s.longitude.values
    X["d_plaza"]=dist(X.lat,X.lon,PLAZA); X["d_virgen"]=dist(X.lat,X.lon,VIRGEN); X["d_alameda"]=dist(X.lat,X.lon,ALAMEDA)
    X["d_acto"]=np.minimum.reduce([np.where(X.ev_mascleta|X.ev_crema,X.d_plaza,9e4),
                                   np.where(X.ev_ofrenda,X.d_virgen,9e4),np.where(X.ev_fuegos,X.d_alameda,9e4)])
    return X
h["anyo"]=h.t.dt.year
# tasa de corte del tramo en días normales (fuera de 15-19) de su año
# corte habitual: solo días ANTERIORES a la semana grande (sin fuga)
norm=h[h.t.dt.day<15].groupby(["segment_id","anyo"]).y.mean().rename("corte_normal")
h=h.join(norm,on=["segment_id","anyo"]); h["corte_normal"]=h.corte_normal.fillna(h.groupby("segment_id").corte_normal.transform("mean")).fillna(0)
X=variables(h); X["corte_normal"]=h.corte_normal.values
FEAT=list(X.columns)

def modelo(): return HistGradientBoostingClassifier(max_iter=300,learning_rate=0.08,max_leaf_nodes=31,min_samples_leaf=20,l2_regularization=1.0,random_state=0)

# ---------- 3. validación: entrenar 2023 -> probar semana grande 2024
tr=(h.anyo==2023).values; te=((h.anyo==2024)&h.t.dt.day.between(15,19)).values
m=modelo().fit(X[tr],h.y[tr]); p=m.predict_proba(X[te])[:,1]; yt=h.y[te].values
def met(pred): return {"precision":round(precision_score(yt,pred,zero_division=0),3),"recall":round(recall_score(yt,pred,zero_division=0),3),"f1":round(f1_score(yt,pred,zero_division=0),3)}
umbral=0.5
# línea base 1: "igual que un día normal"
b1=(h.corte_normal[te].values>=0.5).astype(int)
# línea base 2: "igual que el mismo día y hora de 2023"
k23=h[h.anyo==2023].assign(dh=lambda x:x.t.dt.strftime("%d-%H")).set_index(["segment_id","dh"]).y
dh=h[te].t.dt.strftime("%d-%H"); b2=pd.Series(list(zip(h[te].segment_id,dh))).map(k23.to_dict())
cob=b2.notna().mean(); b2=b2.fillna(0).astype(int).values
res={"test":"semana grande 2024 (15-17 mar), modelo entrenado solo con 2023",
     "filas_test":int(te.sum()),"tasa_real_de_cortes":round(float(yt.mean()),3),
     "modelo":{**met((p>=umbral).astype(int)),"auc":round(roc_auc_score(yt,p),3)},
     "base_dia_normal":met(b1),
     "base_mismo_dia_2023":{**met(b2),"cobertura":round(float(cob),2)}}
print(json.dumps(res,indent=1,ensure_ascii=False))
json.dump(res,open("resultados/validacion_cortes.json","w"),indent=1,ensure_ascii=False)
h.assign(p=np.nan).iloc[np.where(te)[0]].assign(p=p).to_parquet("resultados/val_cortes_2024.parquet")

# ---------- 4. modelo final 2023+2024 -> predicción Fallas 2027
# calibración: predicciones "deja un día fuera" -> regresión isotónica (corrige que el modelo se quede corto)
from sklearn.isotonic import IsotonicRegression
P=np.full(len(h),np.nan)
for a,dd in [(2023,15),(2023,17),(2023,18),(2023,19),(2024,15),(2024,16),(2024,17)]:
    te_=((h.anyo==a)&(h.t.dt.day==dd)).values
    P[te_]=modelo().fit(X[~te_],h.y[~te_]).predict_proba(X[te_])[:,1]
ok=~np.isnan(P); iso=IsotonicRegression(out_of_bounds="clip").fit(P[ok],h.y[ok])
c0=pd.DataFrame({"t":h.t[ok].values,"y":h.y[ok].values,"p":P[ok],"pc":iso.predict(P[ok])}).groupby("t").sum()
cal={"error_calles_hora_sin_calibrar":round((c0.p-c0.y).abs().mean(),1),"error_calles_hora_calibrado":round((c0.pc-c0.y).abs().mean(),1),
     "error_relativo_sin_%":round((c0.p-c0.y).abs().sum()/c0.y.sum()*100,1),"error_relativo_cal_%":round((c0.pc-c0.y).abs().sum()/c0.y.sum()*100,1)}
print("calibración:",cal); json.dump(cal,open("resultados/calibracion_cortes.json","w"),indent=1)
mf=modelo().fit(X,h.y)
horas=pd.date_range("2027-03-15","2027-03-19 23:00",freq="h")
g=pd.MultiIndex.from_product([seg.index,horas],names=["segment_id","t"]).to_frame(index=False)
g["corte_normal"]=g.segment_id.map(h.groupby("segment_id").corte_normal.mean()).fillna(0)
Xg=variables(g); Xg["corte_normal"]=g.corte_normal.values
g["prob_corte"]=iso.predict(mf.predict_proba(Xg[FEAT])[:,1])
g=g.join(seg,on="segment_id")
g.to_csv("resultados/prediccion_cortes_2027.csv",index=False)
print("predicción 2027:",len(g),"filas")
