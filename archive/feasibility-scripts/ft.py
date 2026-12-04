import json,sys,collections
d=json.load(open(sys.argv[1]))
print("total filetypes:",len(d))
print(collections.Counter(x["process"] for x in d).most_common())
for x in d:
    print(f'{x["filetype"]:45} | {x["process"][:28]:28} | {x["data_type"][:45]:45} | {x["period_covered"]:6} | {x["publication_frequency"]}')
