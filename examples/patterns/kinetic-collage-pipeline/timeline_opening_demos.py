import json,os
os.chdir(os.path.join(os.path.dirname(__file__),".."))
I=json.load(open("clipinfo2.json")); I.update(json.load(open("clipinfo_dm.json")))
DUR_={k:I[k]["dur"] for k in I}
S={"b1":0,"dm1":3.3}
S["b2"]=round(S["dm1"]+DUR_["dm1"]+0.65,3); S["dm2"]=round(S["b2"]+DUR_["b2"]+0.6,3)
S["b3"]=round(S["dm2"]+DUR_["dm2"]+0.8,3); S["b4"]=round(S["b3"]+DUR_["b3"]+0.09,3); S["b5"]=round(S["b4"]+DUR_["b4"]+0.31,3)
CUT5=3.38
D={k:I[k]["dur"] for k in S}; D["b5"]=CUT5
words={k:I[k]["words"] for k in S}
def wt(k,prefix):
    for w in words[k]:
        if w["w"].lower().strip(".,").startswith(prefix): return round(S[k]+w["s"],3)
total=round(S["b5"]+CUT5+0.55,3)
cues={"drop":wt("b4","drops"),"wrong":wt("b4","wrong"),"hold":round(S["b5"]+CUT5,3)}
T={"S":S,"dur":D,"words":words,"cues":cues,"total":total}
open("assets/timeline.js","w").write("window.TL="+json.dumps(T)+";")
print(json.dumps({"S":S,"cues":cues,"total":total}))
