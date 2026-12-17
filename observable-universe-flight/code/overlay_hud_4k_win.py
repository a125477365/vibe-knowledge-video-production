import json,math,subprocess,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
inp,outp,tlj=sys.argv[1],sys.argv[2],sys.argv[3]
d=json.load(open(tlj));rows=d['rows'];tl=d['timeline'];centres={k:np.array(v) for k,v in d['centres_km'].items()}
centres['sun']=np.zeros(3)
CN=dict(earth='地球',moon='月球',sun='太阳',mars='火星',jupiter='木星',saturn='土星',uranus='天王星',neptune='海王星',pluto='冥王星',proxima='比邻星',orion='猎户座大星云',horsehead='马头星云',lagoon='礁湖星云',eagle='鹰状星云',omega='欧米伽星团',galcenter='银河系中心',milkyway='银河系')
NEXT=dict(earth='火星',mars='木星',jupiter='土星',saturn='天王星',uranus='海王星',neptune='冥王星',pluto='比邻星',proxima='猎户座大星云',orion='马头星云',horsehead='礁湖星云',lagoon='鹰状星云',eagle='欧米伽星团',omega='银河系中心',galcenter='银河系',milkyway='可观测宇宙边缘')
W,H,FPS=3840,2160,24
S=3
FB=os.environ.get('FONT_BOLD',r'C:\Windows\Fonts\msyhbd.ttc');FR=os.environ.get('FONT_REG',r'C:\Windows\Fonts\msyh.ttc')
f36=ImageFont.truetype(FB,108);f30=ImageFont.truetype(FB,90);f22=ImageFont.truetype(FR,66);f20=ImageFont.truetype(FR,60);f18=ImageFont.truetype(FR,54);f26=ImageFont.truetype(FB,78)
# transparent gradient bottom overlay (alpha 0 -> 150), original picture visible through it
grad=Image.new('RGBA',(W,H),(0,0,0,0));ga=np.zeros((H,W,4),dtype=np.uint8)
for y in range(H):
    if y>1290:ga[y,:,3]=int(150*((y-1290)/870)**1.5)
grad=Image.fromarray(ga,'RGBA')
def interp(t):
    i=max(0,min(int(t/0.1),len(rows)-2));u=max(0,min(t/0.1-i,1));a,b=rows[i],rows[i+1];r={}
    for k in('pos_km','aim','up'):r[k]=(np.array(a[k])*(1-u)+np.array(b[k])*u).tolist()
    r['target']=a['target'];r['phase']=a['phase'];return r
def tlinfo(t):
    i=max(0,min(int(t),len(tl)-2));u=max(0,min(t-i,1));a,b=tl[i],tl[i+1]
    return a['speed_km_s']*(1-u)+b['speed_km_s']*u,a['dist_earth_km']*(1-u)+b['dist_earth_km']*u,a['dist_target_km']*(1-u)+b['dist_target_km']*u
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
    if r['target'] and r['target'] not in ks:ks.append(r['target'])
    if ('cruise' in ph or 'flyby' in ph) and 'sun' not in ks and t<470:ks.append('sun')
    if ph=='solar_lookback':ks=['earth','mars','jupiter','saturn','uranus','neptune','pluto','sun'] if t<470 else []
    if ph in('mw_recede','universe_recede','universe_hold'):ks=['milkyway']
    return ks
def fmt_dist(km):
    ly=9.4607e12
    if km<1e6:return f'{km:,.0f} km'
    if km<1e8:return f'{km/1e4:,.0f} 万 km'
    if km<ly*0.5:return f'{km/1e8:,.2f} 亿 km'
    if km<ly*1e4:return f'{km/ly:,.0f} 光年'
    if km<ly*1e8:return f'{km/ly/1e4:,.1f} 万光年'
    return f'{km/ly/1e8:,.1f} 亿光年'
def fmt_speed(v):
    c=299792.458
    if v<c*0.5:return f'{v*3600:,.0f}','km/h'
    return f'{v/c:,.2f}' if v/c<100 else f'{v/c:,.0f}','倍光速'
def state(t,ph):
    if 'approach' in ph:return '减速中'
    if 'flyby' in ph or 'opening' in ph:return '飞掠中'
    if ph=='universe_hold':return '已停下 · 回望'
    if 'lookback' in ph or 'recede' in ph:return '远离中 · 回望'
    return '加速中'
MWIMG=Image.open(os.environ.get('NAV_MW_IMG','../assets/milkyway_reconstruction.jpg')).convert('RGBA').resize((552,552))
_m=Image.new('L',(552,552),0);ImageDraw.Draw(_m).ellipse([0,0,552,552],fill=255);MWIMG.putalpha(_m)
def nav(dr,t,pos,vel,img=None):
    # right-bottom minimap: solar system inside solar system, milky way inside galaxy, removed outside
    if t>=1074:return
    cx,cy,R=3345,1755,276
    dr.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(255,255,255,160),width=1)
    if t<494:
        # orbit rings (log scale) + sun + ship dot
        for k in('earth','mars','jupiter','saturn','uranus','neptune','pluto'):
            r=np.linalg.norm(centres[k]);rr=42+186*math.log10(r/1.5e8+1)/math.log10(40)
            dr.ellipse([cx-rr,cy-rr*0.42,cx+rr,cy+rr*0.42],outline=(200,200,220,110),width=1)
        dr.ellipse([cx-12,cy-12,cx+12,cy+12],fill=(255,200,60))
        p=np.array(pos);r=np.linalg.norm(p);rr=min(42+186*math.log10(r/1.5e8+1)/math.log10(40),R-6)
        ang=math.atan2(p[2],p[0]);sx,sy=cx+rr*math.cos(ang),cy+rr*0.42*math.sin(ang)
        ship_icon(dr,sx,sy,vel[0],vel[2]*0.42)
        dr.text((cx+114,cy+R-72),'太阳系',font=f18,fill=(220,220,220))
    else:
        if img is not None:img.alpha_composite(MWIMG,(cx-R,cy-R))
        dr.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(255,255,255,160),width=1)
        mw=centres['milkyway'];p=np.array(pos)-mw;r=np.linalg.norm(p)
        rr=min(30+234*math.log10(r/9.4607e15+1)/math.log10(60),R-6)
        ang=math.atan2(p[2],p[0]);sx,sy=cx+rr*math.cos(ang),cy+rr*math.sin(ang)
        # solar system marker
        sp=-mw;sr=np.linalg.norm(sp);srr=min(30+234*math.log10(sr/9.4607e15+1)/math.log10(60),R-6)
        sang=math.atan2(sp[2],sp[0]);ssx,ssy=cx+srr*math.cos(sang),cy+srr*math.sin(sang)
        dr.ellipse([ssx-9,ssy-9,ssx+9,ssy+9],fill=(255,200,60))
        dr.text((ssx+18,ssy-30),'太阳系',font=f18,fill=(220,220,220))
        ship_icon(dr,sx,sy,vel[0],vel[2])

def ship_icon(dr,x,y,vx,vy):
    # small rocket with flame, nose toward flight direction, label 飞船
    n=math.hypot(vx,vy)
    if n<1e-9:vx,vy=1,0;n=1
    ux,uy=vx/n,vy/n;px,py=-uy,ux
    nose=(x+27*ux,y+27*uy);tail=(x-15*ux,y-15*uy)
    dr.polygon([(x-33*ux,y-33*uy),(tail[0]+9*px,tail[1]+9*py),(tail[0]-9*px,tail[1]-9*py)],fill=(255,140,40))
    dr.polygon([nose,(x+3*ux+12*px,y+3*uy+12*py),(tail[0]+9*px,tail[1]+9*py),(tail[0]-9*px,tail[1]-9*py),(x+3*ux-12*px,y+3*uy-12*py)],fill=(255,255,255),outline=(180,180,190))
    dr.ellipse([x+9*ux-6,y+9*uy-6,x+9*ux+6,y+9*uy+6],fill=(90,160,255))
    dr.text((x+24,y-54),'飞船',font=f18,fill=(255,255,255))
import glob,os
files=sorted(glob.glob(os.path.join(inp,'f*.jpg')))
means=[];diffs=[];prev=None
for i in range(0,384,24):
    im=np.asarray(Image.open(files[i]).resize((320,180)).convert('L'),dtype=float)
    diffs.append(0 if prev is None else float(np.abs(im-prev).mean()));prev=im
jump=max((diffs[i],i) for i in range(1,16))[1];prev=None;best=(0,jump*24)
for i in range(max(0,(jump-1)*24),min(len(files),(jump+1)*24)):
    im=np.asarray(Image.open(files[i]).resize((320,180)).convert('L'),dtype=float)
    if prev is not None:
        dd=float(np.abs(im-prev).mean())
        if dd>best[0]:best=(dd,i)
    prev=im
start=best[1];print('start_frame',start,flush=True)
dec=subprocess.Popen(['ffmpeg','-v','error','-framerate','24','-start_number',str(start),'-i',os.path.join(inp,'f%07d.jpg'),'-frames:v',str(1214*24),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','h264_nvenc','-pix_fmt','yuv420p','-cq','21','-preset','fast',outp],stdin=subprocess.PIPE)
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3:break
    img=Image.frombytes('RGB',(W,H),buf).convert('RGBA');t=n/FPS;r=interp(t)
    img.alpha_composite(grad);dr=ImageDraw.Draw(img)
    # target labels (same as labels version)
    for k in keys(t,r):
        if k not in centres:continue
        pr=project(r,centres[k])
        if not pr:continue
        x,y,dist=pr;lx=min(max(x+60,24),W-510);ly=min(max(y-168,24),H-156)
        txt=CN.get(k,k)
        if r['phase']=='solar_lookback' and k=='sun' and t>=455:txt='太阳系'
        dr.text((lx+6,ly+6),txt,font=f36,fill=(0,0,0));dr.text((lx,ly),txt,font=f36,fill=(255,255,255))
        dr.ellipse([x-9,y-9,x+9,y+9],fill=(255,220,80))
    if r['phase']=='solar_lookback' and t>=470:
        dr.text((W//2-162,180),'太阳系',font=f36,fill=(255,255,255))
    speed,de,dt=tlinfo(t)
    # speed gauge bottom-left: arc icon, number BELOW arc (no overlap)
    gx,gy,gr=330,1800,138
    dr.text((gx-156,gy-gr-102),'速度 SPEED',font=f20,fill=(255,255,255))
    dr.arc([gx-gr,gy-gr,gx+gr,gy+gr],start=180,end=360,fill=(120,120,130),width=21)
    frac=max(0.02,min(1,(math.log10(max(speed,1))+1)/14))
    dr.arc([gx-gr,gy-gr,gx+gr,gy+gr],start=180,end=180+180*frac,fill=(255,255,255),width=21)
    num,unit=fmt_speed(speed)
    tw=dr.textlength(num,font=f30);dr.text((gx-tw/2,gy+30),num,font=f30,fill=(255,255,255))
    tw=dr.textlength(unit,font=f18);dr.text((gx-tw/2,gy+138),unit,font=f18,fill=(210,210,210))
    # centre: T+, state/destination, distances (no milestone timeline)
    tt=f'T+ {int(t)//3600:02d}:{int(t)%3600//60:02d}:{int(t)%60:02d}'
    tw=dr.textlength(tt,font=f30);dr.text((W/2-tw/2,1800),tt,font=f30,fill=(255,255,255))
    dest=NEXT.get(r['target'],'') if 'cruise' in r['phase'] else CN.get(r['target'],'')
    line2=f"{state(t,r['phase'])} · 飞向{dest}" if dest else state(t,r['phase'])
    tw=dr.textlength(line2,font=f22);dr.text((W/2-tw/2,1926),line2,font=f22,fill=(240,240,240))
    line3=f'距地球 {fmt_dist(de)}   距{CN.get(r["target"],"目标")} {fmt_dist(dt)}'
    tw=dr.textlength(line3,font=f20);dr.text((W/2-tw/2,2028),line3,font=f20,fill=(205,205,215))
    i2=max(0,min(int(t/0.1),len(rows)-2));vel=(np.array(rows[i2+1]['pos_km'])-np.array(rows[i2]['pos_km'])).tolist();nav(dr,t,r['pos_km'],vel,img)
    enc.stdin.write(img.convert('RGB').tobytes());n+=1
dec.wait();enc.stdin.close();enc.wait();print('frames',n)
