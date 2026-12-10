import numpy as np, soundfile as sf, json, os
from kokoro import KPipeline
p=KPipeline(lang_code='a')
lines=[('Milo','Oh no! The rainbow has disappeared! Where did all the colours go?'),('Pip','I found three colours under the mushrooms. Can you help me find the others?'),('Milo','Look! Red, orange and yellow! Let us put them together.'),('Pip','And here are green, blue and purple. We did it together!'),('Milo','Wow! The rainbow is back! Thank you, Pip. Everything is brighter with a friend.')]
sr=24000; chunks=[]; shots=[]; subs=[]; elapsed=0
def stamp(t):
 ms=round(t*1000);return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
for speaker,line in lines:
 a=np.concatenate([np.asarray(x[2]) for x in p(line,voice='af_heart' if speaker=='Milo' else 'am_michael',speed=.88)])
 n=max(84,int(np.ceil((len(a)/sr+1)*12))); length=n*2000
 a=np.pad(a,(0,length-len(a)));chunks.append(a);shots.append(dict(speaker=speaker,frames=n))
 subs.append(f'{len(subs)+1}\n{stamp(elapsed)} --> {stamp(elapsed+n/12-.2)}\n{speaker}: {line}\n');elapsed+=n/12
voice=np.concatenate(chunks);music=np.zeros_like(voice)
for i,start in enumerate(range(0,len(voice),12000)):
 t=np.arange(min(12000,len(voice)-start))/sr;freq=[261.63,329.63,392,523.25,392,329.63,293.66,392][i%8]
 music[start:start+len(t)]=.035*np.sin(2*np.pi*freq*t)*np.exp(-7*t)
sf.write('pilot.wav',np.clip(voice+music,-1,1),sr)
json.dump(shots,open('pilot_timing.json','w'));open('pilot.srt','w').write('\n'.join(subs));os.makedirs('pilot_frames',exist_ok=True)
