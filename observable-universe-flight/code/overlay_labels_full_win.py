import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
inp,outp,tlj=sys.argv[1],sys.argv[2],sys.argv[3]
offset=float(sys.argv[4]) if len(sys.argv)>4 else 0.0
d=json.load(open(tlj)); rows=d['rows']; centres={k:np.array(v) for k,v in d['centres_km'].items()}
centres['sun']=np.zeros(3)
CN=dict(earth='地球',moon='月球',sun='太阳',mars='火星',jupiter='木星',saturn='土星',uranus='天王星',neptune='海王星',pluto='冥王星',proxima='比邻星',orion='猎户座大星云',horsehead='马头星云',lagoon='礁湖星云',eagle='鹰状星云',omega='欧米伽星团',galcenter='银河系中心',milkyway='银河系')
W,H,FPS=1280,720,24
font=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',36)
def interp(t):
 if t<=0:return rows[0]
 if t>=rows[-1]['t']:return rows[-1]
 i=int(t/0.1);u=t/0.1-i;a,b=rows[i],rows[min(i+1,len(rows)-1)];r={}
 for k in('pos_km','aim','up'):r[k]=(np.array(a[k])*(1-u)+np.array(b[k])*u).tolist()
 r['target']=a['target'];r['phase']=a['phase'];return r
def project(r,pt):
 p=np.array(r['pos_km']);aim=np.array(r['aim']);aim/=np.linalg.norm(aim)
 up=np.array(r['up']);up=up-aim*np.dot(up,aim);up/=np.linalg.norm(up)
 right=np.cross(aim,up);v=pt-p;dist=np.linalg.norm(v);v/=dist;z=np.dot(v,aim)
 if z<0.25:return None
 tanh=math.tan(math.radians(22.5));tanv=tanh*H/W
 x=(np.dot(v,right)/z)/tanh;y=(np.dot(v,up)/z)/tanv
 if abs(x)>1.02 or abs(y)>1.02:return None
 return(W/2+x*W/2,H/2-y*H/2,dist)
def keys(t,r):
 ph=r['phase'];ks=[]
 if t<55:ks+=['earth','moon','sun']
 tgt=r['target']
 if tgt and tgt not in ks:ks.append(tgt)
 if 'cruise' in ph or 'flyby' in ph:
  if 'sun' not in ks and t<470:ks.append('sun')
 if ph=='solar_lookback':
  # planets early, converge to solar system label later handled as sol->太阳系
  ks=['earth','mars','jupiter','saturn','uranus','neptune','pluto','sun'] if t<470 else []
 if ph in('mw_recede','universe_recede','universe_hold'):ks=['milkyway']
 return ks
dec=subprocess.Popen(['ffmpeg','-v','error','-i',inp,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','veryfast','-movflags','+faststart',outp],stdin=subprocess.PIPE)
n=0
while True:
 buf=dec.stdout.read(W*H*3)
 if len(buf)<W*H*3:break
 img=Image.frombytes('RGB',(W,H),buf);dr=ImageDraw.Draw(img);t=n/FPS-offset
 if t>=0:
  r=interp(t)
  for k in keys(t,r):
   if k not in centres:continue
   pr=project(r,centres[k])
   if not pr:continue
   x,y,dist=pr;lx=min(max(x+20,8),W-170);ly=min(max(y-56,8),H-52)
   txt=CN.get(k,k)
   if r['phase']=='solar_lookback' and k=='sun' and t>=455:txt='太阳系'
   dr.text((lx+2,ly+2),txt,font=font,fill=(0,0,0));dr.text((lx,ly),txt,font=font,fill=(255,255,255))
   dr.ellipse([x-3,y-3,x+3,y+3],fill=(255,220,80))
  if r['phase']=='solar_lookback' and t>=470:
   dr.text((W//2-54,60),'太阳系',font=font,fill=(255,255,255))
 enc.stdin.write(img.tobytes());n+=1
dec.wait();enc.stdin.close();enc.wait();print('frames',n)
