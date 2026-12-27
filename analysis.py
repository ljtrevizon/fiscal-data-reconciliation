"""Comparación de fuentes fiscales sin imponer equivalencia institucional."""
from pathlib import Path
import pandas as pd
import numpy as np
import json
import os
from urllib.request import urlopen

# 1. Archivos y correspondencias
base = Path(__file__).resolve().parent
salida = base / ("results_excel" if os.getenv("CEPAL_XLSX") else "results")
salida.mkdir(exist_ok=True)
if not (salida / ".gitignore").exists():
    (salida / ".gitignore").write_text("*\n")

url = base / "imf_world_revenue.csv"
api = "https://api-cepalstat.cepal.org/cepalstat/api/v1/indicator/1246/data?lang=es"
cache = salida / "cepal_1246.json"
paises = dict(zip("Brasil|Chile|Costa Rica|Bolivia (Estado Plurinacional de)|Cuba|Colombia|Ecuador|El Salvador|Guatemala|Haití|Honduras|México|Nicaragua|Panamá|Paraguay|Perú|República Dominicana|Uruguay|Venezuela (República Bolivariana de)|Antigua y Barbuda|Bahamas|Barbados|Belice|Dominica|Granada|Guyana|Jamaica|Saint Kitts y Nevis|San Vicente y las Granadinas|Santa Lucía|Suriname|Trinidad y Tabago|Argentina".split("|"),
                  "BRA CHL CRI BOL CUB COL ECU SLV GTM HTI HND MEX NIC PAN PRY PER DOM URY VEN ATG BHS BRB BLZ DMA GRD GUY JAM KNA VCT LCA SUR TTO ARG".split(),strict=True))
series = {"G11_POGDP_PT_R.POGDP_PT":"tax", "G1_POGDP_PT_R.POGDP_PT":"revenue"}
categorias = {"Ingresos tributarios":"tax","Ingreso total y donaciones":"revenue"}
llave = ["iso3","year","concept"]
grupos = ["iso3","scope","concept"]

w = pd.read_csv(url,dtype=str)
w["iso3"] = w.SERIES_CODE.str[:3]
w["concept"] = w.SERIES_CODE.str[4:].str.rsplit(".",n=1).str[0].map(series)
w = w[w.concept.notna() & w.iso3.isin(paises.values()) & w.OBS_MEASURE.eq("OBS_VALUE")]
w = w.melt(id_vars=["iso3","concept"],value_vars=[str(y) for y in range(2000,2025)],
           var_name="year",value_name="imf")

# El Excel es opcional. Se lee solo si se proporciona una ruta externa.
excel = os.getenv("CEPAL_XLSX")
if excel:
    c = pd.read_excel(excel, sheet_name="datos")
    print("Fuente CEPALSTAT: Excel local")
else:
    if cache.exists():
        raw = cache.read_bytes()
    else:
        with urlopen(api, timeout=90) as respuesta:
            raw = respuesta.read()
    payload = json.loads(raw)
    body = payload["body"]
    if not payload["header"]["success"] or int(body["metadata"]["indicator_id"]) != 1246:
        raise ValueError("Respuesta inesperada de CEPALSTAT")
    c = pd.DataFrame(body["data"])
    for dim in body["dimensions"]:
        etiquetas = {m["id"]: m["name"] for m in dim["members"]}
        c[dim["name"]] = c["dim_" + str(dim["id"])].map(etiquetas)
    if c.empty or c["Cobertura institucional__OpGobierno"].isna().any():
        raise ValueError("Verifica los datos del indicador 1246")
    print("Fuente CEPALSTAT: API", body["credits"][0]["description"])
    if not cache.exists():
        cache.write_bytes(raw)

c["iso3"] = c["País__ESTANDAR"].map(paises)
c["concept"] = c["Clasificación económica Operaciones del gobierno"].map(categorias)
c = c.rename(columns={"Cobertura institucional__OpGobierno":"scope","Años__ESTANDAR":"year","value":"eclac"})
assert c.iso3.notna().all(), "Revisar nombres de país"
c = c.loc[c.concept.notna(),llave+["scope","eclac"]]
# 2. No sumar niveles institucionales ni impuestos con ingresos totales.
for df,col in [(w,"imf"),(c,"eclac")]:
    df["year"] = df.year.astype(int)
    df[col] = pd.to_numeric(df[col],errors="coerce")
c = c[c.year.between(2000,2024)]
assert not c.duplicated(grupos+["year"]).any()
assert not w.duplicated(llave).any()
grid = c[grupos].drop_duplicates().merge(pd.DataFrame({"year":range(2000,2025)}),how="cross")
df = grid.merge(c,on=grupos+["year"],how="left",validate="1:1").merge(w,on=llave,how="left",validate="m:1")
df["gap_pp"] = df.eclac - df.imf
df.to_csv(salida/"paired_years.csv",index=False)

# 3. Concordancia de niveles y cambios anuales. Un hueco no representa un año.
rows = []
for key,block in df.groupby(grupos):
    pair = block.dropna(subset=["gap_pp"]).sort_values("year")
    n = len(pair)
    changes = pair.gap_pp.diff().where(pair.year.diff().eq(1))
    corr = pair.eclac.corr(pair.imf) if n>=5 and min(pair.eclac.nunique(),pair.imf.nunique())>1 else np.nan
    rows.append([*key,n,corr,pair.gap_pp.median(),pair.gap_pp.abs().median(),
                 changes.abs().median(),int(changes.count())])
audit = pd.DataFrame(rows, columns=grupos+["n","corr","median_gap_pp","median_abs_pp","change_mae_median_pp","consecutive"])
audit["review"] = (audit.n>=5) & (audit["corr"]>=.9) & (audit.median_abs_pp>=1)
audit.to_csv(salida/"audit.csv",index=False)
assert audit.n.sum()==df.gap_pp.count() and audit.n.le(25).all()
actual = (len(audit), int(audit.n.sum()), int(audit.n.ge(5).sum()), int(audit.review.sum()))
print("Series, pares, elegibles, alertas:", actual)
if actual != (78, 1629, 74, 12):
    print("Los conteos cambiaron. Revisa la edición de las fuentes.")
print(audit[audit.review].head().to_string(index=False))
