import numpy as np, soundfile as sf, json, os
from kokoro import KPipeline

p=KPipeline(lang_code='a')
lines=[
    ('Milo','Oh no! The rainbow has disappeared! Where did all the colours go?'),
    ('Pip','I found three colours under the mushrooms. Can you help me find the others?'),
    ('Milo','Look! Red, orange and yellow! Let us put them together.'),
    ('Pip','And here are green, blue and purple. We did it together!'),
    ('Milo','Wow! The rainbow is back! Thank you, Pip. Everything is brighter with a friend.')
]
sr=24000
chunks=[]
speaker_chunks={'Milo': [], 'Pip': []}
shots=[]
subs=[]
elapsed=0

def stamp(t):
    ms=round(t*1000)
    return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)

for speaker,line in lines:
    speech=np.concatenate([
        np.asarray(chunk[2])
        for chunk in p(line,voice='af_heart' if speaker=='Milo' else 'am_michael',speed=.88)
    ])
    frames=max(168,int(np.ceil((len(speech)/sr+1)*24)))
    sample_count=int(np.ceil(frames*sr/24))
    padded=np.pad(speech,(0,max(0,sample_count-len(speech))))
    chunks.append(padded)
    for name in speaker_chunks:
        speaker_chunks[name].append(padded if name==speaker else np.zeros_like(padded))
    shots.append(dict(speaker=speaker,frames=frames))
    subs.append(f'{len(subs)+1}\n{stamp(elapsed)} --> {stamp(elapsed+frames/24-.2)}\n{speaker}: {line}\n')
    elapsed+=frames/24

voice=np.concatenate(chunks)
music=np.zeros_like(voice)
for i,start in enumerate(range(0,len(voice),12000)):
    t=np.arange(min(12000,len(voice)-start))/sr
    freq=[261.63,329.63,392,523.25,392,329.63,293.66,392][i%8]
    music[start:start+len(t)]=.035*np.sin(2*np.pi*freq*t)*np.exp(-7*t)

sf.write('pilot.wav',np.clip(voice+music,-1,1),sr)
for name,parts in speaker_chunks.items():
    sf.write(f'pilot-{name.lower()}.wav',np.concatenate(parts),sr)
json.dump(shots,open('pilot_timing.json','w'))
open('pilot.srt','w').write('\n'.join(subs))
os.makedirs('pilot_frames',exist_ok=True)
