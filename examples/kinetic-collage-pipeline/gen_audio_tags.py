import json,os
os.chdir(os.path.join(os.path.dirname(__file__),".."))
T=json.loads(open("assets/timeline.js").read().split("=",1)[1].rstrip(";"))
tags=[f'      <audio id="a_{k}" src="assets/audio/{k}.wav" data-start="{t}" data-duration="{T["dur"][k]}" data-track-index="{10+i}" data-volume="1"></audio>' for i,(k,t) in enumerate(T["S"].items())]
tags.append(f'      <audio id="a_music" src="assets/audio/music.wav" data-start="0" data-duration="{T["total"]}" data-track-index="40" data-volume="0.9"></audio>')
s=open("tools/index.tpl.html").read().replace("@AUDIO@","\n".join(tags)).replace("@TOTAL@",str(T["total"]))
open("index.html","w").write(s); print("index.html",T["total"])
