#!/usr/bin/env python3
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT=Path("dist"); OUT.mkdir(exist_ok=True)
W,H,FPS=1280,720,12
VOICE="sk-SK-LukasNeural"
P=[
"Predstav si, že otvoríš jednu plechovku energetického nápoja. Potom druhú. A potom ďalšiu… až ich je pätnásť. Čo by sa dialo s tvojím telom? Toto nie je výzva na skúšku. Je to varovanie, prečo sa s kofeínom neoplatí hazardovať.",
"Najprv záleží na tom, aké veľké sú plechovky a koľko kofeínu obsahujú. Bežná 250-mililitrová plechovka má často približne 80 miligramov kofeínu, no výrobky sa líšia. Pätnásť takých plechoviek by znamenalo približne 1 200 miligramov kofeínu. To je niekoľkonásobne viac než množstvo, ktoré sa pre väčšinu zdravých dospelých považuje za rozumný denný limit.",
"Kofeín blokuje signály únavy v mozgu. V menšom množstve môže zvýšiť bdelosť. Pri veľkej dávke sa však môže objaviť tras, nervozita, nevoľnosť, vracanie, bolesť hlavy a silné búšenie srdca. Môže stúpnuť krvný tlak a človek môže mať problém zaspať.",
"Pri veľmi vysokej dávke už nejde len o nepríjemný pocit. Môžu vzniknúť nebezpečné poruchy srdcového rytmu, kŕče alebo iné vážne komplikácie. Riziko závisí od telesnej hmotnosti, zdravotného stavu, liekov, rýchlosti vypitia aj od presného zloženia nápoja. Cukor a ďalšie stimulanty môžu situáciu ešte skomplikovať.",
"A čo ak sa to naozaj stane? Nepokračuj v pití, necvič, nesnaž sa to vybehať a nevyvolávaj zvracanie. Pri podozrení na predávkovanie kofeínom okamžite kontaktuj toxikologické informačné centrum alebo záchrannú službu. Ak má človek bolesť na hrudi, kolabuje, má kŕče alebo ťažko dýcha, volaj tiesňovú linku ihneď.",
"Pointa je jednoduchá: pätnásť energetických nápojov nie je test odvahy. Je to zbytočné riziko, ktoré môže skončiť v nemocnici. Energiu nedobehneš plechovkami. Najspoľahlivejší základ je spánok, jedlo a voda. A ak potrebuješ kofeín, drž sa odporúčaní na obale a neprekračuj bezpečné množstvá."
]
SC=[("JEDNA PLECHOVKA… POTOM 15","intro",(19,25,43)),("KOĽKO JE TO KOFEÍNU?","caffeine",(29,48,75)),("MOZOG: BDELOSŤ NA MAXIMUM","brain",(44,39,76)),("SRDCE DOSTÁVA ZÁŤAŽ","heart",(87,35,45)),("RIZIKO NIE JE HRA","warning",(49,35,35)),("ČO ROBIŤ PRI PREDÁVKOVANÍ","help",(24,64,65)),("ENERGIU NEDOBEHNEŠ PLECHOVKAMI","end",(25,43,57))]
def F(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n)
def lines(d,s,f,m):
 out=[]; cur=""
 for w in s.split():
  q=(cur+" "+w).strip()
  if d.textbbox((0,0),q,font=f)[2]<=m: cur=q
  else: out.append(cur); cur=w
 if cur: out.append(cur)
 return out
def draw(t,duration,cap):
 i=min(6,int(t/duration*7)); heading,kind,bg=SC[i]
 im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
 for k in range(12):
  xx=(k*137+int(t*35))%W; d.line((xx,0,xx-220,H),fill=tuple(min(255,c+10) for c in bg),width=2)
 d.rounded_rectangle((52,42,1228,150),radius=24,fill=(10,15,25),outline="white",width=2)
 hf=F(38,True); yy=65
 for s in lines(d,heading,hf,1080)[:2]:
  bb=d.textbbox((0,0),s,font=hf); d.text(((W-(bb[2]-bb[0]))/2,yy),s,font=hf,fill="white"); yy+=48
 d.line((80,590,1200,590),fill=(220,220,220),width=4)
 ph=t*2; x=360+int(28*math.sin(ph)); bob=math.sin(ph*2)*8; r=34; lw=9
 d.ellipse((x-r,285+bob,x+r,353+bob),outline="white",width=lw)
 sh=(x,345+bob); hip=(x,470+bob)
 d.line((sh,hip),fill="white",width=lw); d.line((hip,(x-55,585)),fill="white",width=lw); d.line((hip,(x+55,585)),fill="white",width=lw)
 if int(ph*3)%3==0: arms=((x-90,410+bob),(x+90,385+bob))
 elif int(ph*3)%3==1: arms=((x-90,465+bob),(x+90,465+bob))
 else: arms=((x-90,370+bob),(x+90,430+bob))
 d.line((sh,arms[0]),fill="white",width=lw); d.line((sh,arms[1]),fill="white",width=lw)
 if kind in ("intro","caffeine"):
  for n in range(5 if kind=="intro" else 3):
   px=650+n*92; py=380+int(8*math.sin(ph+n))
   d.rounded_rectangle((px,py,px+54,py+130),radius=12,fill=(40,190,130),outline="white",width=4)
   d.text((px+12,py+42),"15",font=F(22,True),fill=(10,30,30))
  if kind=="caffeine": d.text((680,535),"≈ 1 200 mg*",font=F(40,True),fill=(255,230,120))
 elif kind=="brain":
  d.ellipse((650,300,900,500),fill=(210,120,170),outline="white",width=5)
  for a in range(7): d.arc((690+a*28,330,780+a*28,460),0,180,fill=(255,220,240),width=4)
  d.text((925,360),"!",font=F(100,True),fill=(255,220,120))
 elif kind=="heart":
  d.polygon([(760,360),(720,325),(680,330),(650,370),(660,420),(760,510),(860,420),(870,370),(840,330),(800,325)],fill=(220,55,65),outline="white")
  d.line((640,410,700,410,730,365,765,455,800,400,890,400),fill="white",width=7)
 elif kind=="warning":
  d.polygon([(780,290),(930,520),(630,520)],fill=(240,175,50),outline="white")
  d.text((748,365),"!",font=F(120,True),fill=(40,35,25))
 elif kind=="help":
  d.rounded_rectangle((650,320,1000,520),radius=28,fill=(235,245,245),outline="white",width=4)
  d.text((700,355),"POMOC",font=F(55,True),fill=(20,80,80)); d.text((700,435),"112",font=F(62,True),fill=(20,80,80))
 elif kind=="end":
  d.ellipse((680,340,900,560),outline=(120,220,190),width=12)
  d.line((790,365,790,450),fill=(120,220,190),width=12); d.line((790,450,850,490),fill=(120,220,190),width=12)
 if cap:
  cf=F(27,True); ls=lines(d,cap,cf,1050)
  d.rounded_rectangle((70,610,1210,700),radius=18,fill=(5,8,14))
  yy=624
  for s in ls[:2]:
   bb=d.textbbox((0,0),s,font=cf); d.text(((W-(bb[2]-bb[0]))/2,yy),s,font=cf,fill="white"); yy+=34
 return im
def main():
 audio=OUT/"narration.mp3"; text=" ".join(P)
 subprocess.run(["python","-m","edge_tts","--voice",VOICE,"--text",text,"--write-media",str(audio)],check=True)
 dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
 total=sum(len(p.split()) for p in P); cur=0; chunks=[]
 for p in P:
  span=dur*len(p.split())/total; chunks.append((cur,cur+span,p)); cur+=span
 raw=OUT/"silent.mp4"
 proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p",str(raw)],stdin=subprocess.PIPE)
 for i in range(math.ceil(dur*FPS)):
  t=i/FPS; cap=next((p for a,b,p in chunks if a<=t<b),P[-1]); proc.stdin.write(draw(t,dur,cap).tobytes())
 proc.stdin.close()
 if proc.wait()!=0: raise RuntimeError("FFmpeg encoding failed")
 final=OUT/"what-if-15-energy-drinks-sk.mp4"
 subprocess.run(["ffmpeg","-y","-i",str(raw),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(final)],check=True)
 th=draw(0,dur,""); td=ImageDraw.Draw(th); td.rounded_rectangle((70,510,1210,665),radius=25,fill=(5,8,14)); td.text((105,550),"15 ENERGY DRINKOV?!",font=F(54,True),fill=(255,220,90)); th.save(OUT/"thumbnail.jpg",quality=92)
 print(f"VIDEO={final} DURATION={dur:.1f}s")
if __name__=="__main__": main()
