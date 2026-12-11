import os, sys
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQUI)
os.chdir(os.environ.get("FALLESFLOW_DATA", os.path.join(_AQUI, "..", "data")))
os.makedirs("resultados", exist_ok=True)
import pandas as pd, numpy as np, json
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from features import construir, FEATURES
h=pd.read_parquet("horario.parquet"); geo=pd.read_parquet("sensores.parquet")
df=construir(h,geo); print("filas:",len(df),"sensores:",df.detector_id.nunique())
def evaluar(train, test, nombre):
    y=np.log1p(train.intensidad)
    m=HistGradientBoostingRegressor(max_iter=400,learning_rate=0.08,max_leaf_nodes=63,random_state=0)
    m.fit(train[FEATURES],y)
    pred=np.expm1(m.predict(test[FEATURES])).clip(0)
    base=test.perfil_normal.values
    r={"filas_test":len(test),"MAE_modelo":round(float(np.mean(np.abs(pred-test.intensidad))),1),
       "MAE_linea_base":round(float(np.mean(np.abs(base-test.intensidad))),1)}
    r["mejora_pct"]=round((1-r["MAE_modelo"]/r["MAE_linea_base"])*100,1)
    cerca=(test.dist_plaza<1000).values
    r["centro_MAE_modelo"]=round(float(np.mean(np.abs(pred[cerca]-test.intensidad.values[cerca]))),1)
    r["centro_MAE_base"]=round(float(np.mean(np.abs(base[cerca]-test.intensidad.values[cerca]))),1)
    r["centro_mejora_pct"]=round((1-r["centro_MAE_modelo"]/r["centro_MAE_base"])*100,1)
    print(nombre, r); return m, r, pred
res={}
# Test A: semana grande 2023 (15-19 marzo) nunca vista; se entrena con todo lo demás
testA=df[(df.anyo==2023)&(df.semana_grande==1)]; trainA=df.drop(testA.index)
mA,res["A_semana_grande_2023"],predA=evaluar(trainA,testA,"Test A")
# Test B: Fallas 2024 (1-16 marzo) nunca vistas; se entrena con 2023 + días normales 2024
testB=df[(df.anyo==2024)&(df.periodo_fallas==1)]; trainB=df.drop(testB.index)
mB,res["B_fallas_2024"],predB=evaluar(trainB,testB,"Test B")
# Importancia de variables (muestra del test A)
s=testA.sample(min(40000,len(testA)),random_state=0)
pi=permutation_importance(mA,s[FEATURES],np.log1p(s.intensidad),n_repeats=3,random_state=0,n_jobs=1)
imp=sorted(zip(FEATURES,pi.importances_mean),key=lambda x:-x[1])
res["importancia"]=[(f,round(float(v),4)) for f,v in imp]
print(res["importancia"][:8])
testA=testA.assign(pred=predA); testA.to_parquet("resultados/pred_testA_2023.parquet")
json.dump(res,open("resultados/resultados_modelo.json","w"),indent=1,ensure_ascii=False)
