import json,os
os.chdir(os.path.join(os.path.dirname(__file__),".."))
I=json.load(open("clipinfo2.json"))
S={"b1":0,"b2":2.63,"b3":5.33,"b4":8.04,"b5":12.68,"b6a":19.82,"b6e":21.66,"d1":22.62,"d2":23.95,"d3":25.25,"d4":26.75,"b10":33.5,"b11":36.1,"b12":42.42}
D={k:I[k]["dur"] for k in S}
speech_end=round(S["b12"]+D["b12"],3); logo=round(speech_end+0.55,3); total=round(logo+1.8,3)
def wt(k,prefix,occ=0):
    n=0
    for w in I[k]["words"]:
        if w["w"].lower().strip(".,").startswith(prefix):
            if n==occ: return round(S[k]+w["s"],3)
            n+=1
    raise SystemExit(f"{k}:{prefix}")
def idx(k,prefix):
    for i,w in enumerate(I[k]["words"]):
        if w["w"].lower().strip(".,").startswith(prefix): return i
d4=I["d4"]["words"]
def d4t(c):
    for w in d4:
        if any(w["w"].lower().strip(".,").startswith(x) for x in c): return round(S["d4"]+w["s"],3)
cues={"ent_siobhan":d4t(["siobhan"]),"ent_hyundai":d4t(["hyundai"]),"ent_upi":d4t(["upi"]),"ent_nach":d4t(["nat","nash","nach"]),
      "drop":wt("b4","drops"),"intro":wt("b5","introducing"),"save":wt("b11","save"),"every":wt("b11","every")}
tiles=[
 {"id":"phone","scene":"A","cue":0.25},
 {"id":"headset","scene":"A","cue":wt("b1","voice")},
 {"id":"badge","scene":"A","cue":wt("b1","name")},
 {"id":"car","scene":"A","cue":wt("b2","brand")},
 {"id":"bag","scene":"A","cue":wt("b2","and")},
 {"id":"tower","scene":"A","cue":wt("b2","company")},
 {"id":"card","scene":"H","cue":wt("b3","abbreviation")},
 {"id":"qr","scene":"H","cue":wt("b3","mid")},
 {"id":"doc","scene":"H","cue":round(wt("b3","mid")+0.5,3)},
 {"id":"handset","scene":"B","cue":wt("b4","but")},
 {"id":"bull","scene":"B","cue":wt("b4","company")},
 {"id":"chart","scene":"B","cue":wt("b4","the")},
]
sc={"mos1":4.95,"mos2":7.3,"mos3":11.8,"irisClose":18.6,"irisOpen":19.5,"toBlack":round(S["d4"]+D["d4"]+0.25,3)}
fx=[("tick",0,0) for t in []]
fx+=[("whoosh",sc["mos1"],.8),("whoosh",sc["mos2"],.7),("whoosh",sc["mos3"],.8),("swell",cues["intro"]-2.4,.9),("hit",cues["intro"]-0.02,.9),
 ("whoosh",cues["drop"]-0.05,.7),("whoosh",sc["irisClose"],.6),("chime",sc["irisClose"]+0.7,.5),("whoosh",sc["irisOpen"],.7),
 ("tick",S["d1"],.7),("tick",S["d2"],.7),("tick",S["d3"],.7),("whoosh",S["d4"]-0.4,.5),
 ("tick",cues["ent_siobhan"],.6),("tick",cues["ent_hyundai"],.6),("tick",cues["ent_upi"],.6),("tick",cues["ent_nach"],.6),
 ("whoosh",S["b10"]-0.4,.6),("chime",cues["save"]+0.25,.8),("tick",cues["every"]+0.2,.5),("tick",cues["every"]+0.5,.5),("tick",cues["every"]+0.8,.5),("hit",logo,1.0)]
words={k:I[k]["words"] for k in I}
T={"S":S,"dur":D,"speechEnd":speech_end,"logo":logo,"total":total,"cues":cues,"tiles":tiles,"sc":sc,"fx":fx,"words":words}
open("assets/timeline.js","w").write("window.TL="+json.dumps(T)+";")
print(json.dumps({"S":S,"logo":logo,"total":total,"cues":cues,"sc":sc,"tiles":[(t['id'],t['cue']) for t in tiles]},indent=1))
