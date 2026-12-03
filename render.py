#!/usr/bin/env python3
"""Cinematic 2D stickman explainer. 1280x720, animated scenes, Slovak VO and synced captions."""
import math, subprocess, os, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=Path("dist"); OUT.mkdir(exist_ok=True)
W,H,FPS=1280,720,15
VOICE="sk-SK-LukasNeural"
P=[
"Predstav si, že otvoríš jednu plechovku energetického nápoja. Potom druhú. A potom ďalšiu… až ich je pätnásť. Čo by sa dialo s tvojím telom? Toto nie je výzva na skúšku. Je to varovanie, prečo sa s kofeínom neoplatí hazardovať.",
"Najprv záleží na tom, aké veľké sú plechovky a koľko kofeínu obsahujú. Bežná 250-mililitrová plechovka má často približne 80 miligramov kofeínu, no výrobky sa líšia. Pätnásť takých plechoviek by znamenalo približne 1 200 miligramov kofeínu. To je niekoľkonásobne viac než množstvo, ktoré sa pre väčšinu zdravých dospelých považuje za rozumný denný limit.",
"Kofeín blokuje signály únavy v mozgu. V menšom množstve môže zvýšiť bdelosť. Pri veľkej dávke sa však môže objaviť tras, nervozita, nevoľnosť, vracanie, bolesť hlavy a silné búšenie srdca. Môže stúpnuť krvný tlak a človek môže mať problém zaspať.",
"Pri veľmi vysokej dávke už nejde len o nepríjemný pocit. Môžu vzniknúť nebezpečné poruchy srdcového rytmu, kŕče alebo iné vážne komplikácie. Riziko závisí od telesnej hmotnosti, zdravotného stavu, liekov, rýchlosti vypitia aj od presného zloženia nápoja. Cukor a ďalšie stimulanty môžu situáciu ešte skomplikovať.",
"A čo ak sa to naozaj stane? Nepokračuj v pití, necvič, nesnaž sa to vybehať a nevyvolávaj zvracanie. Pri podozrení na predávkovanie kofeínom okamžite kontaktuj toxikologické informačné centrum alebo záchrannú službu. Ak má človek bolesť na hrudi, kolabuje, má kŕče alebo ťažko dýcha, volaj tiesňovú linku ihneď.",
"Pointa je jednoduchá: pätnásť energetických nápojov nie je test odvahy. Je to zbytočné riziko, ktoré môže skončiť v nemocnici. Energiu nedobehneš plechovkami. Najspoľahlivejší základ je spánok, jedlo a voda. A ak potrebuješ kofeín, drž sa odporúčaní na obale a neprekračuj bezpečné množstvá."
]
SCENES=[
("ČO AK VYPIJEŠ 15 ENERGY DRINKOV?","INTRO",(16,27,47),(42,84,113)),
("15 PLECHOVIEK = OBROVSKÁ DÁVKA","DOSE",(24,47,72),(45,104,125)),
("MOZOG IDE NA PLNÉ OBRÁTKY","BRAIN",(44,34,72),(95,66,120)),
("SRDCE POD TLAKOM","HEART",(70,30,43),(135,48,61)),
("TOTO UŽ NIE JE HRA","DANGER",(56,37,26),(140,86,38)),
("AK SA TO STANE, KONAJ","HELP",(18,55,57),(39,120,111)),
("ENERGIA NIE JE SÚŤAŽ","OUTRO",(18,39,55),(43,91,107))]
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n)
def rr(d,xy,r,fill,outline=None,w=1): d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=w)
def center(d,xy,s,f,fill,stroke=0): 
 box=d.textbbox((0,0),s,font=f,stroke_width=stroke); d.text((xy[0]-(box[2]-box[0])/2,xy[1]),s,font=f,fill=fill,stroke_width=stroke,stroke_fill="#101827")
def wrap(d,s,f,maxw):
 out=[]; line=""
 for word in s.split():
  q=(line+" "+word).strip()
  if d.textbbox((0,0),q,font=f)[2]<=maxw: line=q
  else:
   if line: out.append(line)
   line=word
 if line: out.append(line)
 return out
def gradient(c1,c2):
 im=Image.new("RGB",(W,H)); pix=im.load()
 for y in range(H):
  t=y/H; c=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3))
  for x in range(W): pix[x,y]=c
 return im
def can(d,x,y,s=1,angle=0):
 ww,hh=int(62*s),int(138*s)
 rr(d,(x,y,x+ww,y+hh),int(12*s),"#21b8a6","#d7fff8",max(2,int(3*s)))
 d.rectangle((x+int(8*s),y+int(12*s),x+ww-int(8*s),y+int(20*s)),fill="#b6fff0")
 rr(d,(x+ww*.28,y-int(8*s),x+ww*.72,y+int(5*s)),int(4*s),"#b7c9d6")
 center(d,(x+ww/2,y+hh*.35),"ENERGY",font(max(8,int(10*s)),True),"#073e45")
 center(d,(x+ww/2,y+hh*.54),"+" ,font(max(18,int(30*s)),True),"#ffffff")
def stick(d,x,y,scale=1,pose="talk",color="#f7f5ef",phase=0,face="normal"):
 lw=max(4,int(9*scale)); bob=math.sin(phase*5)*5*scale
 head=35*scale; hy=y-180*scale+bob
 d.ellipse((x-head,hy-head,x+head,hy+head),outline=color,width=lw)
 # eyes and expression
 if face=="scared":
  d.ellipse((x-15*scale,hy-7*scale,x-7*scale,hy+2*scale),fill=color)
  d.ellipse((x+7*scale,hy-7*scale,x+15*scale,hy+2*scale),fill=color)
  d.arc((x-12*scale,hy+8*scale,x+12*scale,hy+28*scale),180,360,fill=color,width=max(2,lw//2))
 else:
  d.ellipse((x-15*scale,hy-5*scale,x-8*scale,hy+2*scale),fill=color)
  d.ellipse((x+8*scale,hy-5*scale,x+15*scale,hy+2*scale),fill=color)
  d.arc((x-13*scale,hy+2*scale,x+13*scale,hy+23*scale),5,175,fill=color,width=max(2,lw//2))
 sh=(x,y-140*scale+bob); hip=(x,y-55*scale+bob)
 d.line((sh,hip),fill=color,width=lw)
 if pose=="panic": arms=((x-72*scale,y-180*scale+bob),(x+72*scale,y-180*scale+bob))
 elif pose=="point": arms=((x-68*scale,y-85*scale+bob),(x+110*scale,y-165*scale+bob))
 elif pose=="help": arms=((x-90*scale,y-160*scale+bob),(x+90*scale,y-160*scale+bob))
 else: arms=((x-72*scale,y-85*scale+bob),(x+72*scale,y-105*scale+bob))
 d.line((sh,arms[0]),fill=color,width=lw); d.line((sh,arms[1]),fill=color,width=lw)
 d.line((hip,(x-52*scale,y+bob)),fill=color,width=lw); d.line((hip,(x+55*scale,y+bob)),fill=color,width=lw)
def scene_frame(idx,local,span,caption):
 title,kind,c1,c2=SCENES[idx]
 im=gradient(c1,c2); d=ImageDraw.Draw(im)
 # ambient graphic grid / dots
 for x in range(35,W,80):
  for y in range(190,H-100,80):
   d.ellipse((x,y,x+3,y+3),fill=tuple(min(255,c+18) for c in c2))
 # cinematic header
 rr(d,(48,34,1232,122),22,"#0b1422","#91b4c8",2)
 d.text((78,57),title,font=font(34,True),fill="#ffffff")
 d.text((1090,66),f"0{idx+1} / 07",font=font(20,True),fill="#a9c6d8")
 # scene stage
 rr(d,(48,150,1232,570),30,"#101d2a","#66859b",2)
 # stage floor
 d.ellipse((140,480,1140,620),fill="#172d3b")
 t=local/max(span,.01); pulse=(math.sin(local*5)+1)/2
 if kind=="INTRO":
  # cans build up from one to fifteen with pop
  for k in range(15):
   row=k//5; col=k%5; x=665+col*78; y=280+row*72+int(8*math.sin(local*3+k))
   can(d,x,y,.52)
  stick(d,350,490,1.12,"panic" if t>.6 else "talk",phase=local,face="scared" if t>.6 else "normal")
  center(d,(870,505),"15×",font(62,True),"#ffe08a")
 elif kind=="DOSE":
  for k in range(5):
   can(d,180+k*95,330,.7)
  stick(d,790,500,1.0,"point",phase=local)
  rr(d,(890,260,1150,430),24,"#fff1c9","#f6ca67",3)
  center(d,(1020,285),"≈ 1 200",font(42,True),"#263b52")
  center(d,(1020,340),"mg kofeínu*",font(24,True),"#263b52")
  center(d,(1020,390),"*orientačný príklad",font(14),"#526578")
 elif kind=="BRAIN":
  # stylized brain icon with neural sparks
  d.ellipse((770,235,1035,475),fill="#c77fa9",outline="#ffe2f2",width=7)
  for k in range(5):
   d.arc((790+k*30,260,900+k*22,445),0,300,fill="#ffe2f2",width=5)
  for k in range(9):
   xx=760+((k*61+int(local*85))%330); yy=235+(k*43)%230
   d.line((xx,yy,xx+18,yy-20),fill="#ffdf7e",width=4)
   d.ellipse((xx+14,yy-25,xx+23,yy-16),fill="#ffdf7e")
  stick(d,380,500,1.1,"panic",phase=local,face="scared")
  center(d,(900,510),"TRAS • ÚZKOSŤ • NEVOĽNOSŤ",font(23,True),"#ffe6f2")
 elif kind=="HEART":
  # anatomical symbolic heart + ECG
  d.ellipse((790,250,1010,470),fill="#b82f4e",outline="#ffd3da",width=7)
  d.polygon([(800,360),(900,490),(1000,360)],fill="#b82f4e")
  pts=[(680,390),(755,390),(790,330),(830,440),(870,360),(910,390),(1090,390)]
  d.line(pts,fill="#fff4e9",width=8,joint="curve")
  stick(d,365,500,1.1,"panic",phase=local,face="scared")
  for k in range(3):
   d.arc((740-k*18,210-k*18,1060+k*18,500+k*18),200,340,fill="#ff9eac",width=3)
 elif kind=="DANGER":
  d.polygon([(900,210),(1110,500),(690,500)],fill="#f4b544",outline="#fff1c9")
  center(d,(900,285),"!",font(150,True),"#402a1b")
  stick(d,370,500,1.15,"panic",phase=local,face="scared")
  for k in range(4):
   d.arc((280-k*15,250-k*15,465+k*15,490+k*15),180,330,fill="#ffca76",width=4)
 elif kind=="HELP":
  # phone and medical cross
  rr(d,(780,210,1020,500),28,"#eaf7f4","#9be0d0",6)
  rr(d,(810,250,990,445),12,"#173d49")
  center(d,(900,275),"POMOC",font(24,True),"#ffffff")
  center(d,(900,335),"112",font(70,True),"#79e0c1")
  d.rectangle((880,405,920,415),fill="#d6f5eb")
  stick(d,365,500,1.1,"help",phase=local)
  d.ellipse((275,255,425,405),outline="#8ce0ca",width=7)
  d.rectangle((337,285,363,375),fill="#8ce0ca"); d.rectangle((305,317,395,343),fill="#8ce0ca")
 else:
  # calm sunrise / water / bed icon
  d.ellipse((790,220,1050,480),fill="#f5c96b")
  d.rectangle((680,400,1120,500),fill="#2d7180")
  for k in range(5):
   yy=420+k*17; d.arc((700,yy,1100,yy+35),0,180,fill="#b5e6dc",width=4)
  stick(d,390,500,1.15,"talk",phase=local)
  rr(d,(820,300,1060,370),18,"#fff4d6")
  center(d,(940,316),"SPÁNOK + VODA",font(20,True),"#31495a")
 # subtitle card, bottom safe area
 rr(d,(55,590,1225,690),20,"#08111d","#7292a5",2)
 cf=font(25,True); ls=wrap(d,caption,cf,1080)
 for j,line in enumerate(ls[:2]): center(d,(640,603+j*34),line,cf,"#ffffff")
 # progress indicator
 d.rectangle((55,704,1225,712),fill="#40566a")
 d.rectangle((55,704,55+int(1170*(idx+t)/7),712),fill="#53d8b0")
 return im
def main():
 audio=OUT/"narration.mp3"
 text=" ".join(P)
 subprocess.run(["python","-m","edge_tts","--voice",VOICE,"--rate","-4%","--text",text,"--write-media",str(audio)],check=True)
 dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
 weights=[len(x.split()) for x in P]; total=sum(weights); spans=[dur*w/total for w in weights]
 chunks=[]; cur=0
 for p,span in zip(P,spans): chunks.append((cur,cur+span,p)); cur+=span
 raw=OUT/"silent.mp4"
 proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",str(raw)],stdin=subprocess.PIPE)
 for n in range(math.ceil(dur*FPS)):
  t=n/FPS; idx=0
  for k,(a,b,cap) in enumerate(chunks):
   if a<=t<b: idx=k; break
  local=t-chunks[idx][0]; span=spans[idx]
  proc.stdin.write(scene_frame(idx,local,span,chunks[idx][2]).tobytes())
 proc.stdin.close()
 if proc.wait()!=0: raise RuntimeError("video encoding failed")
 final=OUT/"what-if-15-energy-drinks-sk.mp4"
 subprocess.run(["ffmpeg","-y","-i",str(raw),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(final)],check=True)
 scene_frame(0,0,spans[0],P[0]).save(OUT/"thumbnail.jpg",quality=94)
 print(f"VIDEO={final} DURATION={dur:.1f}s FPS={FPS}")
if __name__=="__main__": main()
