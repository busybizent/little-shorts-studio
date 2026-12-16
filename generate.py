import os, random, math, subprocess, textwrap, datetime
from PIL import Image, ImageDraw, ImageFont
from kokoro import KPipeline
import soundfile as sf
import numpy as np
os.makedirs("output",exist_ok=True)
pipe=KPipeline(lang_code="b")
rng=random.Random(datetime.date.today().isoformat())
W,H=1080,1920
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",64)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",38)
plots=[("a lost kite","asked a friend to help","Together they returned the kite.","Kindness makes a difference."),("a tiny seed","watered it every morning","A bright flower finally appeared.","Good things take patience."),("a tricky puzzle","tried one piece at a time","Soon the picture was complete.","Keep trying!"),("a lonely friend","invited them to play","They laughed together all afternoon.","Everyone deserves a friend."),("a basket of apples","shared them with friends","Everyone enjoyed a tasty snack.","Sharing brings joy.")]
rng.shuffle(plots)
# Keep the existing 2D workflow running, but do not scale output volume to five
# shorts per day until the user has approved the quality gate. A deliberate
# override is possible for a future, explicitly approved run.
DAILY_SHORT_LIMIT = int(os.environ.get("DAILY_SHORT_LIMIT", "1"))
if DAILY_SHORT_LIMIT < 1:
 raise ValueError("DAILY_SHORT_LIMIT must be at least 1")
for i,plot in enumerate(plots[:DAILY_SHORT_LIMIT]):
 # This is the independent 2D rabbit series, not the Milo/Pip kitten-and-dragon pilot.
 # Keep one truthful identity and one consistent voice across daily episodes.
 name="Benny"
 lines=[f"Meet {name}, the little rabbit.",f"One day, {name} found {plot[0]}.",f"{name} {plot[1]}.",plot[2],plot[3]]
 parts=[]
 for j,line in enumerate(lines):
  audio=np.concatenate([np.asarray(a) for _,_,a in pipe(line,voice="bf_emma")])
  audio=np.concatenate([np.zeros(4800),audio,np.zeros(12000)])
  duration=len(audio)/24000
  sf.write("voice.wav",audio,24000)
  cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i","voice.wav","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"scene{j}.mp4"]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  bg=Image.new("RGB",(W,H)); d=ImageDraw.Draw(bg)
  for y in range(H):
   q=y/H; d.line((0,y,W,y),fill=(int(155+75*q),int(205+35*q),int(245-40*q)))
  d.ellipse((-500,1100,1600,2200),fill="#91c99b")
  d.ellipse((780,150,950,320),fill="#ffe39a")
  for f in range(math.ceil(duration*24)):
   t=f/24; im=bg.copy(); d=ImageDraw.Draw(im)
   for k in range(3):
    x=int((k*430+t*18)%1450)-200
    d.ellipse((x,340,x+280,460),fill="#f8fcff")
   x=540+int(25*math.sin(t*2)); y=780+int(15*math.sin(t*4))
   d.ellipse((x-220,y+440,x+220,y+500),fill="#6ba880")
   for dx in [-115,115]:
    d.ellipse((x+dx-65,y-320,x+dx+65,y-40),fill="#f4b986",outline="#bd805d",width=5)
    d.ellipse((x+dx-30,y-280,x+dx+30,y-90),fill="#f8d2cb")
   d.ellipse((x-170,y+100,x+170,y+450),fill="#f4b986",outline="#bd805d",width=5)
   d.ellipse((x-220,y-180,x+220,y+220),fill="#f4b986",outline="#bd805d",width=5)
   for dx in [-80,80]:
    d.ellipse((x+dx-25,y-30,x+dx+25,y+30),fill="#30263b")
    d.ellipse((x+dx-12,y-22,x+dx+3,y-7),fill="white")
   d.ellipse((x-20,y+55,x+20,y+85),fill="#a65f70")
   d.arc((x-45,y+65,x+45,y+125),0,180,fill="#804a60",width=8)
   d.rounded_rectangle((55,1460,1025,1800),radius=48,fill="#fffdf7")
   for k,l in enumerate(textwrap.wrap(line,24)):
    d.text((540,1530+k*78),l,font=font,fill="#26364a",anchor="mt")
   d.text((540,110),"LITTLE SHORTS STUDIO",font=small,fill="#26364a",anchor="mt")
   p.stdin.write(im.tobytes())
  p.stdin.close()
  if p.wait(): raise RuntimeError("ffmpeg failed")
  parts.append(f"scene{j}.mp4")
 with open("concat.txt","w") as f: f.write("".join("file '"+part+"'\n" for part in parts))
 subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","concat.txt","-c","copy",f"output/{i+1:02d}-{name}.mp4"],check=True)
