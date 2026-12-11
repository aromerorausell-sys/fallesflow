"""Fase 2: variables por sensor y hora para FallesFlow."""
import pandas as pd, numpy as np
from datetime import date
PLAZA=(39.4699,-0.3763); ALAMEDA=(39.4612,-0.3600); VIRGEN=(39.4765,-0.3752)
FESTIVOS={date(2023,3,20),date(2024,3,19),date(2024,3,29)}
EXCLUIR_NORMAL={date(2024,3,28),date(2024,3,29),date(2024,3,30),date(2024,3,31)}  # Semana Santa 2024
def dist(lat,lon,p):
    R=6371000;p1,p2=np.radians(p[0]),np.radians(lat);dphi=p2-p1;dl=np.radians(lon-p[1])
    a=np.sin(dphi/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2;return 2*R*np.arcsin(np.sqrt(a))
def tipo_dia(d):
    if d in FESTIVOS or d.weekday()==6: return 2
    return 1 if d.weekday()==5 else 0
def construir(h, geo):
    df=h.dropna(subset=["intensidad"]).copy()
    df["fecha"]=df.t.dt.date; df["anyo"]=df.t.dt.year; df["hora"]=df.t.dt.hour
    df["tipo_dia"]=df.fecha.map(tipo_dia); df["dia_semana"]=df.t.dt.weekday
    m,dd=df.t.dt.month,df.t.dt.day
    df["periodo_fallas"]=((m==3)&(dd<=19)).astype(int)
    df["semana_grande"]=((m==3)&(dd>=15)&(dd<=19)).astype(int)
    df["dias_hasta_19"]=np.where(m==3,19-dd,np.where(m==2,19+(29-dd),-99)).clip(-15,40)
    h_=df.hora
    df["ev_mascleta"]=((df.periodo_fallas==1)&h_.isin([13,14])).astype(int)
    df["ev_ofrenda"]=((m==3)&dd.isin([17,18])&((h_>=15)|(h_<=1))).astype(int)
    df["ev_noche_fuegos"]=((m==3)&dd.isin([15,16,17,18])&(h_.isin([23,0,1]))).astype(int)
    df["ev_cremà"]=((m==3)&(dd==19)&(h_>=20)).astype(int)
    df["ev_plantà"]=((m==3)&(((dd==15)&(h_>=20))|((dd==16)&(h_<=8)))).astype(int)
    geo=geo[geo.latitude.between(39.38,39.56)&geo.longitude.between(-0.45,-0.28)]  # quita 17 espiras con coordenadas erróneas
    g=geo.set_index("detector_id")
    df=df.join(g,on="detector_id").dropna(subset=["latitude"])
    df["dist_plaza"]=dist(df.latitude,df.longitude,PLAZA)
    df["dist_alameda"]=dist(df.latitude,df.longitude,ALAMEDA)
    df["dist_virgen"]=dist(df.latitude,df.longitude,VIRGEN)
    # perfil normal del sensor: mediana por (año, tipo de día, hora) en días sin Fallas, festivos ni Semana Santa
    normal=df[(df.periodo_fallas==0)&(~df.fecha.isin(FESTIVOS))&(~df.fecha.isin(EXCLUIR_NORMAL))&(df.t.dt.month.isin([2,3]))]
    perfil=normal.groupby(["detector_id","anyo","tipo_dia","hora"]).intensidad.median().rename("perfil_normal")
    df=df.join(perfil,on=["detector_id","anyo","tipo_dia","hora"])
    # perfil general del sensor (respaldo si falta su tipo de día)
    p2=normal.groupby(["detector_id","anyo","hora"]).intensidad.median().rename("perfil_hora")
    df=df.join(p2,on=["detector_id","anyo","hora"])
    df["perfil_normal"]=df.perfil_normal.fillna(df.perfil_hora)
    return df.dropna(subset=["perfil_normal"])
FEATURES=["perfil_normal","hora","tipo_dia","dia_semana","periodo_fallas","semana_grande","dias_hasta_19",
          "ev_mascleta","ev_ofrenda","ev_noche_fuegos","ev_cremà","ev_plantà","dist_plaza","dist_alameda","dist_virgen","latitude","longitude"]
