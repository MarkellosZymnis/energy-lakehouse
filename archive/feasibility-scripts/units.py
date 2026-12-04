import sys,warnings,pandas as pd
warnings.filterwarnings("ignore")
d=sys.argv[1]
SECT={"ΛΙΓΝΙΤΙΚΕΣ ΜΟΝΑΔΕΣ":"lignite","ΠΕΤΡΕΛΑΙΚΕΣ ΜΟΝΑΔΕΣ":"oil","ΜΟΝΑΔΕΣ Φ. ΑΕΡΙΟΥ":"gas","ΥΔΡΟΗΛΕΚΤΡΙΚΕΣ ΜΟΝΑΔΕΣ":"hydro","ΑΝΑΝΕΩΣΙΜΑ":"res"}
def units(f):
    df=pd.read_excel(f,sheet_name=0,header=None); cur=None; out={}
    for _,r in df.iterrows():
        a=str(r[1]).strip()
        if a in SECT: cur=SECT[a]; continue
        if a.upper().startswith(("TOTAL","ΣΥΝΟΛΟ")): cur=None if a.upper().startswith("TOTAL RES") else cur; 
        if cur and a!="nan" and not a.upper().startswith(("TOTAL","ΣΥΝΟΛΟ")): out[a]=cur
    return out
u15=units(f"{d}/SystemRealizationSCADA_2015.xls"); u26=units(f"{d}/SystemRealizationSCADA_2026.xls")
import collections
print("2015 units by fuel:",collections.Counter(u15.values()))
print("2026 units by fuel:",collections.Counter(u26.values()))
print("only 2015 (retired/renamed):",len(set(u15)-set(u26)), sorted(set(u15)-set(u26))[:15])
print("only 2026 (new/renamed):",len(set(u26)-set(u15)), sorted(set(u26)-set(u15))[:15])
for dd in ["20260329","20251026"]:
    x=pd.read_excel(f"{d}/dst_{dd}.xls",sheet_name=0,header=None)
    hdr=[v for v in x.iloc[1].tolist()[1:] if str(v)!="nan"]
    vals=[v for v in x.iloc[2].tolist()[1:] if str(v)!="nan"]
    print(dd,"hour columns:",len(hdr),"values:",len(vals),"last hdr:",hdr[-2:])
