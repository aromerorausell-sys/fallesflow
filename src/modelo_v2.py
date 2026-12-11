"""FallesFlow v2: limpieza de días congelados/incompletos + tiempo + variables de evento por distancia + objetivo relativo."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)

import pandas as pd, numpy as np, json, warnings; warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from features import construir, FEATURES as F1, dist, PLAZA, ALAMEDA, VIRGEN
h=pd.read_parquet("horario.parquet"); geo=pd.read_parquet("sensores.parquet")
# --- limpieza: días con <20 horas o con la ciudad "plana" (datos congelados)
s=h.dropna().groupby("t").intensidad.sum(); dd=s.groupby(s.index.date).agg(["std","mean","count"])
malos=set(dd[(dd["count"]<20)|(dd["std"]/dd["mean"]<0.05)].index)
print("días eliminados:",sorted(str(x) for x in malos))
h=h[~h.t.dt.date.isin(malos)]
df=construir(h,geo)
# --- tiempo
W=pd.read_parquet("tiempo.parquet"); df=df.join(W,on="t")
# --- variables de evento con distancia: lejanía al acto que está ocurriendo a esa hora
BIG=20000.0
def d_si(cond,p): return np.where(cond,dist(df.latitude,df.longitude,p),BIG)
df["d_mascleta"]=d_si(df.ev_mascleta==1,PLAZA)
df["d_ofrenda"]=d_si(df.ev_ofrenda==1,VIRGEN)
df["d_fuegos"]=d_si(df.ev_noche_fuegos==1,ALAMEDA)
df["d_crema"]=d_si(df["ev_cremà"]==1,PLAZA)
df["d_semana_grande_plaza"]=np.where(df.semana_grande==1,df.dist_plaza,BIG)
F2=F1+["temperature","precipitation","wind_speed","d_mascleta","d_ofrenda","d_fuegos","d_crema","d_semana_grande_plaza"]
K=20.0
def ajustar(train,feats,relativo):
    y=np.log((train.intensidad+K)/(train.perfil_normal+K)) if relativo else np.log1p(train.intensidad)
    m=HistGradientBoostingRegressor(max_iter=250,learning_rate=0.1,max_leaf_nodes=63,min_samples_leaf=50,l2_regularization=1.0,random_state=0)
    return m.fit(train[feats],y)
def predecir(m,test,feats,relativo):
    p=m.predict(test[feats])
    return ((np.exp(p)*(test.perfil_normal+K))-K).clip(0).values if relativo else np.expm1(p).clip(0)
def met(test,pred):
    y=test.intensidad.values; b=test.perfil_normal.values; c=(test.dist_plaza<1000).values
    w=lambda p,msk: np.abs(p[msk]-y[msk]).sum()/y[msk].sum()*100
    a=np.ones(len(y),bool)
    return {"error_ciudad_%":round(w(pred,a),1),"base_ciudad_%":round(w(b,a),1),"error_centro_%":round(w(pred,c),1),"base_centro_%":round(w(b,c),1)}
tests={"A_semana_grande_2023":(df.anyo==2023)&(df.semana_grande==1),
       "B_fallas_2024":(df.anyo==2024)&(df.periodo_fallas==1)}
import sys
SOLO=sys.argv[1] if len(sys.argv)>1 else None
res={}
for nombre,msk in tests.items():
    if SOLO and not nombre.startswith(SOLO): continue
    test,train=df[msk],df[~msk]
    train=train.sample(min(len(train),450000),random_state=0)
    v1=ajustar(train,F1,False); v2=ajustar(train,F2,True)
    r1=met(test,predecir(v1,test,F1,False)); p2=predecir(v2,test,F2,True); r2=met(test,p2)
    res[nombre]={"v1_limpio":r1,"v2":r2}; print(nombre,"\n  v1:",r1,"\n  v2:",r2)
    if nombre.startswith("A"):
        test.assign(pred_v2=p2).to_parquet("resultados/pred_testA_v2.parquet")
        sm=test.sample(15000,random_state=0)
        pi=permutation_importance(v2,sm[F2],np.log((sm.intensidad+K)/(sm.perfil_normal+K)),n_repeats=2,random_state=0)
        res["importancia_v2"]=[(f,round(float(v),4)) for f,v in sorted(zip(F2,pi.importances_mean),key=lambda x:-x[1])][:10]
        print(res["importancia_v2"])
json.dump(res,open(f"resultados/resultados_v2_{SOLO}.json","w"),indent=1,ensure_ascii=False)
