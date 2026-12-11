"""Comprobaciones del modelo de cortes: fuga de datos, validación inversa, calibración, estabilidad."""
import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)

import numpy as np, pandas as pd, json, warnings; warnings.filterwarnings("ignore")
import importlib.util, sys, io, contextlib
# reutilizamos el código de cortes.py sin la parte de predicción (se ejecuta y nos quedamos con h, X, FEAT, modelo)
src=open(os.path.join(_AQUI,"cortes.py")).read().split("# ---------- 3.")[0]
# FIX fuga: 'corte_normal' solo con días ANTERIORES al 15 de marzo
src=src.replace('norm=h[~h.t.dt.day.between(15,19)]','norm=h[h.t.dt.day<15]')
g={}; 
with contextlib.redirect_stdout(io.StringIO()): exec(src,g)
h,X,FEAT,modelo=g["h"],g["X"],g["FEAT"],g["modelo"]
from sklearn.metrics import f1_score, recall_score, precision_score, roc_auc_score
def evalua(tr,te,semilla=0):
    m=modelo(); m.set_params(random_state=semilla); m.fit(X[tr],h.y[tr]); p=m.predict_proba(X[te])[:,1]; y=h.y[te].values
    t=h[te].t; cnt=pd.DataFrame({"t":t.values,"y":y,"p":p}).groupby("t").sum()
    return {"auc":round(roc_auc_score(y,p),3),"precision":round(precision_score(y,p>=.5),3),"recall":round(recall_score(y,p>=.5),3),"f1":round(f1_score(y,p>=.5),3),
            "cortes_reales_por_hora":round(cnt.y.mean(),1),"cortes_previstos_por_hora":round(cnt.p.mean(),1),
            "error_medio_n_calles_por_hora":round((cnt.p-cnt.y).abs().mean(),1),"corr_horaria":round(cnt.p.corr(cnt.y),2)}
sg=h.t.dt.day.between(15,19)
R={}
R["A_2023_a_2024 (sin fuga)"]=evalua((h.anyo==2023).values,((h.anyo==2024)&sg).values)
R["B_2024_a_2023 (inversa)"]=evalua((h.anyo==2024).values,((h.anyo==2023)&sg).values)
R["estabilidad_semillas_A"]=[evalua((h.anyo==2023).values,((h.anyo==2024)&sg).values,s)["f1"] for s in [1,2,3]]
# por día en B (2023: incluye ofrenda y cremà, que 2024 no tiene)
for d in [15,17,18,19]:
    R[f"B_dia_{d}"]=evalua((h.anyo==2024).values,((h.anyo==2023)&(h.t.dt.day==d)).values)
print(json.dumps(R,indent=1,ensure_ascii=False))
json.dump(R,open("resultados/verificacion_cortes.json","w"),indent=1,ensure_ascii=False)
