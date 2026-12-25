import json,subprocess,os
os.chdir(os.path.join(os.path.dirname(__file__),".."))
subprocess.run(["ffmpeg","-v","error","-y","-i","vo/belle.wav","-af","loudnorm=I=-17:TP=-2:LRA=7","-ar","44100","-ac","1","vo/belle_n.wav"],check=True)
B=json.load(open("vo/belle.json"))["words"]
SEG={"b1":(0,2.63),"b2":(2.63,5.33),"b3":(5.33,8.04),"b4":(8.04,12.68),"b5":(12.68,19.82),"b6a":(19.82,21.66),"b6e":(21.66,22.49),"b10":(26.60,28.79),"b11":(28.79,34.62),"b12":(34.62,38.347)}
info=json.load(open("clipinfo.json"))
out={}
for k,(a,b) in SEG.items():
    af=["-af","volume=0.75,highpass=f=200,lowpass=f=7000,aecho=0.8:0.7:110|230:0.35|0.18,apad=pad_dur=0.6"] if k=="b6e" else []
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i","vo/belle_n.wav",*af,"-ar","44100","-ac","1",f"assets/audio/{k}.wav"],check=True)
    ws=[{"w":w["word"],"s":round(max(0,w["start"]-a),2),"e":round(min(b,w["end"])-a,2)} for w in B if w["start"]>=a-0.02 and w["start"]<b-0.02]
    out[k]={"dur":round(b-a+(0.6 if k=="b6e" else 0),3),"words":ws,"text":" ".join(w["w"] for w in ws),"lead":ws[0]["s"]}
for k in ["d1","d2","d3","d4"]: out[k]=info[k]; out[k]["lead"]=0
json.dump(out,open("clipinfo2.json","w"),indent=1)
for k,v in out.items(): print(k,v["dur"],"lead",v["lead"],"|",v["text"])
