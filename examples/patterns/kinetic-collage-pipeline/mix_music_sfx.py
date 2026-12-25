import json,subprocess,os
os.chdir(os.path.join(os.path.dirname(__file__),".."))
T=json.loads(open("assets/timeline.js").read().split("=",1)[1].rstrip(";"))
S,D,tot=T["S"],T["dur"],T["total"]
ins=[];fl=[]
for i,(k,t) in enumerate(S.items()):
    ins+=["-i",f"assets/audio/{k}.wav"]; fl.append(f"[{i}:a]adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
n=len(S); fl.append("".join(f"[s{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,apad=whole_dur={tot},atrim=0:{tot}[sp]")
subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fl),"-map","[sp]","speech.wav"],check=True)
dip0,dip1=S["b11"]-0.2,S["b11"]+D["b11"]+0.2
bedf=(f"[0:a]aloop=loop=-1:size=2e9,atrim=0:{tot},volume=0.6,volume='if(between(t,{dip0},{dip1}),0.55,1)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={tot-2.2}:d=2.2[b];"
      f"[b][1:a]sidechaincompress=threshold=0.02:ratio=7:attack=15:release=450:makeup=1[bd]")
subprocess.run(["ffmpeg","-v","error","-y","-i","sfx/bed1.mp3","-i","speech.wav","-filter_complex",bedf,"-map","[bd]","-ar","44100","bed_ducked.wav"],check=True)
cues=T["fx"]; ins=["-i","bed_ducked.wav"]; fl=[]
for i,(f,t,v) in enumerate(cues,1):
    ins+=["-i",f"sfx/{f}.mp3"]; ms=max(0,int(t*1000)); fl.append(f"[{i}:a]volume={v},aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[x{i}]")
fl.append("[0:a]aformat=sample_rates=44100:channel_layouts=stereo[b0]")
fl.append("[b0]"+"".join(f"[x{i}]" for i in range(1,len(cues)+1))+f"amix=inputs={len(cues)+1}:normalize=0,atrim=0:{tot},alimiter=limit=0.9[m]")
subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fl),"-map","[m]","assets/audio/music.wav"],check=True)
print("mix ok",tot)
