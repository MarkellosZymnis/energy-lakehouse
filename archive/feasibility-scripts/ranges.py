import json,sys,glob,os,collections
rows=collections.defaultdict(dict); exts=collections.defaultdict(set)
for f in sorted(glob.glob(os.path.join(sys.argv[1],"*.json"))):
    ft,y=os.path.basename(f)[:-5].rsplit("_",1)
    try: d=json.load(open(f))
    except Exception: d=None
    if not isinstance(d,list): rows[ft][y]="ERR"; continue
    rows[ft][y]=len(d)
    for x in d: exts[ft].add(x["file_path"].rsplit(".",1)[-1].lower())
ys=["2012","2015","2018","2020","2021","2023","2025","2026"]
print(f'{"filetype":32}'+"".join(f"{y:>6}" for y in ys)+"  ext")
for ft in rows: print(f"{ft:32}"+"".join(f"{str(rows[ft].get(y,'-')):>6}" for y in ys)+"  "+",".join(sorted(exts[ft])))
