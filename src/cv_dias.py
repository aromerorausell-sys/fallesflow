"""Validación 'deja un día fuera': entrena con todo menos un día de semana grande y predice ese día."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)

import numpy as np, pandas as pd, json, io, contextlib, warnings; warnings.filterwarnings("ignore")
from sklearn.metrics import f1_score, recall_score, precision_score, roc_auc_score
src=open(os.path.join(_AQUI,"cortes.py")).read().split("# ---------- 3.")[0]; g={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,g)
h,X,modelo=g["h"],g["X"],g["modelo"]
dias=[(2023,15),(2023,17),(2023,18),(2023,19),(2024,15),(2024,16),(2024,17)]
P=np.full(len(h),np.nan); filas=[]
for a,d in dias:
    te=((h.anyo==a)&(h.t.dt.day==d)).values; tr=~te
    m=modelo().fit(X[tr],h.y[tr]); p=m.predict_proba(X[te])[:,1]; P[te]=p; y=h.y[te].values
    c=pd.DataFrame({"t":h.t[te].values,"y":y,"p":p}).groupby("t").sum()
    filas.append({"dia":f"{d}/03/{a}","horas":len(c),"recall":round(recall_score(y,p>=.5),2),"precision":round(precision_score(y,p>=.5,zero_division=0),2),
                  "f1":round(f1_score(y,p>=.5),2),"auc":round(roc_auc_score(y,p),3),"reales_h":round(c.y.mean(),1),"previstas_h":round(c.p.mean(),1),
                  "pico_real":int(c.y.max()),"pico_previsto":int(round(c.p.max()))})
T=pd.DataFrame(filas); print(T.to_string(index=False))
msk=~np.isnan(P); y=h.y[msk].values; p=P[msk]
glob={"auc":round(roc_auc_score(y,p),3),"f1":round(f1_score(y,p>=.5),3),"precision":round(precision_score(y,p>=.5),3),"recall":round(recall_score(y,p>=.5),3)}
c=pd.DataFrame({"t":h.t[msk].values,"y":y,"p":p}).groupby("t").sum()
glob.update({"error_medio_calles_por_hora":round((c.p-c.y).abs().mean(),1),"error_relativo_%":round((c.p-c.y).abs().sum()/c.y.sum()*100,1),"corr_horaria":round(c.p.corr(c.y),2)})
# calibración: por tramos de probabilidad
b=pd.cut(p,[0,.1,.3,.5,.7,.9,1]); cal=pd.DataFrame({"p":p,"y":y}).groupby(b).agg(prob_media=("p","mean"),frecuencia_real=("y","mean"),n=("y","size")).round(2)
print("\nGLOBAL:",glob); print("\nCalibración:\n",cal.to_string())
json.dump({"por_dia":filas,"global":glob,"calibracion":cal.reset_index().astype(str).to_dict("records")},open("resultados/cv_dias_cortes.json","w"),indent=1,ensure_ascii=False)
