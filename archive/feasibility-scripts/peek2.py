import sys,warnings,pandas as pd
warnings.filterwarnings("ignore")
d=sys.argv[1]
df=pd.read_excel(f"{d}/SystemRealizationSCADA_2026.xls",sheet_name=0,header=None)
lab=df[[1,2]].astype(str)
print("SystemRealizationSCADA 2026: section/row labels (col1|col2), non-null:")
for i,r in df.iterrows():
    a,b=str(r[1]),str(r[2])
    if a!="nan" or (b!="nan" and not b.replace('.','').isdigit()):
        print(i,"|",a[:40],"|",b[:40], "| hours cols non-null:", int(r[2:27].notna().sum()))
for dd in ["20260329","20251026"]:
    x=pd.read_excel(f"{d}/dst_{dd}.xls",sheet_name=0,header=None)
    hdr=x.iloc[1].dropna().tolist()
    print(dd,"header cells:",len(hdr),"last:",hdr[-3:], "row2 nonnull:",int(x.iloc[2].notna().sum()))
