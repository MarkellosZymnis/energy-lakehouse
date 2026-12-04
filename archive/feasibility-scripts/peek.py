import sys,glob,os,pandas as pd
pd.set_option("display.width",250); pd.set_option("display.max_columns",30); pd.set_option("display.max_colwidth",28)
for f in sorted(glob.glob(os.path.join(sys.argv[1],"*.xls*"))):
    x=pd.ExcelFile(f)
    print("\n#####",os.path.basename(f),"sheets:",x.sheet_names)
    for s in x.sheet_names[:2]:
        df=x.parse(s,header=None)
        print(f"--- sheet {s!r} shape={df.shape}")
        print(df.iloc[:8,:12].to_string())
