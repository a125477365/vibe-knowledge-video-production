#!/usr/bin/env python3
"""English vertical opening, same structure as zh v3:
AI Webb clip -> original Webb frame band -> arrow/box zoom stages -> fade.
Duration 34.25s (en voice 33.148 + 0.1 lead + ~1.0 tail)."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS=None
W,H,FPS=2160,3840,60
DUR=34.25
SRC=os.path.expanduser("photos_v4/18d_mom_z14_weic2603c_clean_original.jpg")
AI=os.path.expanduser("assets/jwst_ai_opening_9x16.mp4")
MOM=(14767.0,6375.0); OW,OH=24568,10240
VIEWS=[(12117.0,0.0,5760.0,10240.0),(13327.0,3559.0,2880.0,5120.0),(14047.0,4967.0,1440.0,2560.0),(14317.0,5575.0,900.0,1600.0)]
full=Image.open(SRC).convert("RGB"); half=full.resize((OW//2,OH//2),Image.LANCZOS)
cache={}
def base(view):
    key=tuple(round(v/4) for v in view)
    if key in cache: return cache[key].copy()
    x,y,w,h=view; src,s=(half,0.5) if w>=5000 else (full,1.0)
    crop=src.crop((round(x*s),round(y*s),round((x+w)*s),round((y+h)*s))).resize((W,H),Image.LANCZOS)
    if len(cache)>10: cache.clear()
    cache[key]=crop; return crop.copy()
def ext_image():
    if 'ext' in cache: return cache['ext'].copy()
    band=half.resize((W,round(OH/OW*W)),Image.LANCZOS)
    bg=full.crop((12117,0,12117+5760,10240)).resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(8))
    canvas=bg.point(lambda v:int(v*0.45))
    canvas.paste(band,(0,(H-band.height)//2))
    cache['ext']=canvas; return canvas.copy()
def mom_screen(view):
    x,y,w,h=view; return ((MOM[0]-x)/w*W,(MOM[1]-y)/h*H)
EXT_MOM=(MOM[0]/OW*W,(H-900)//2+MOM[1]/OH*900)
def draw_arrow(img,mx,my,alpha,slide=1.0):
    if alpha<=0: return img
    dx,dy=-0.80,-0.60; sl=(1-slide)*90
    tip=(mx+dx*(54+sl),my+dy*(54+sl)); tail=(mx+dx*(324+sl),my+dy*(324+sl))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); a=int(255*alpha)
    d.line([tail,tip],fill=(0,0,0,int(a*0.55)),width=17); d.line([tail,tip],fill=(255,255,255,a),width=9)
    ang=math.atan2(tip[1]-tail[1],tip[0]-tail[0])
    for da in (2.75,-2.75):
        hx=tip[0]+54*math.cos(ang+da); hy=tip[1]+54*math.sin(ang+da)
        d.line([tip,(hx,hy)],fill=(0,0,0,int(a*0.55)),width=17); d.line([tip,(hx,hy)],fill=(255,255,255,a),width=9)
    return Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB")
def draw_box(img,rect,alpha):
    if alpha<=0: return img
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); a=int(255*alpha)
    x0,y0,x1,y1=rect; d.rectangle([x0,y0,x1,y1],outline=(255,255,255,a),width=4)
    L=54
    for cx,cy,sx,sy in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([cx,cy,cx+sx*L,cy],fill=(255,255,255,a),width=7); d.line([cx,cy,cx,cy+sy*L],fill=(255,255,255,a),width=7)
    return Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB")
def ease(u):
    u=min(1,max(0,u)); return 4*u**3 if u<0.5 else 1-(-2*u+2)**3/2
def lerp(a,b,u): return a+(b-a)*u
def box_rect_in(view,nextview):
    x,y,w,h=view; nx,ny,nw,nh=nextview
    return ((nx-x)/w*W,(ny-y)/h*H,(nx+nw-x)/w*W,(ny+nh-y)/h*H)
# stages: (arrow, box, zoom_start, zoom_end, view_index -1=ext)
STAGES=[(9.6,11.0,11.5,13.3,-1),(13.3,14.7,15.2,17.0,0),(17.0,18.4,18.9,20.7,1),(20.7,22.1,22.6,24.4,2)]
def frame_global(g):
    black=0
    if g>DUR-0.7: black=(g-(DUR-0.7))/0.7
    if g<9.6:
        img=ext_image()
    else:
        done=False; img=None
        for a0,b0,z0,z1,vi in STAGES:
            nxt=vi+1
            if a0<=g<b0:
                img=ext_image() if vi==-1 else base(VIEWS[vi])
                mx,my=EXT_MOM if vi==-1 else mom_screen(VIEWS[vi])
                alpha=min(1,(g-a0)/0.35,(b0-g)/0.3+0.001)
                img=draw_arrow(img,mx,my,max(0,alpha),ease(min(1,(g-a0)/0.45))); done=True; break
            if b0<=g<z0:
                img=ext_image() if vi==-1 else base(VIEWS[vi])
                if vi==-1:
                    rect=(12117/OW*W,(H-900)//2,(12117+5760)/OW*W,(H-900)//2+900)
                else: rect=box_rect_in(VIEWS[vi],VIEWS[nxt])
                img=draw_box(img,rect,min(1,(g-b0)/0.4)); done=True; break
            if z0<=g<z1:
                u=ease((g-z0)/(z1-z0))
                if vi==-1:
                    ext=ext_image(); rect=(12117/OW*W,(H-900)//2,(12117+5760)/OW*W,(H-900)//2+900)
                    crop_rect=(lerp(0,rect[0],u),lerp(0,rect[1],u),lerp(W,rect[2],u),lerp(H,rect[3],u))
                    img=ext.crop([round(v) for v in crop_rect]).resize((W,H),Image.LANCZOS)
                    if u>0.7: img=Image.blend(img,base(VIEWS[0]),(u-0.7)/0.3)
                    bx=(rect[0]-crop_rect[0])/(crop_rect[2]-crop_rect[0])*W; by=(rect[1]-crop_rect[1])/(crop_rect[3]-crop_rect[1])*H
                    bx1=(rect[2]-crop_rect[0])/(crop_rect[2]-crop_rect[0])*W; by1=(rect[3]-crop_rect[1])/(crop_rect[3]-crop_rect[1])*H
                    ba=1 if u<0.65 else max(0,1-(u-0.65)/0.35)
                    img=draw_box(img,(bx,by,bx1,by1),ba)
                else:
                    view=tuple(lerp(VIEWS[vi][i],VIEWS[nxt][i],u) for i in range(4))
                    img=base(view)
                    ba=1 if u<0.65 else max(0,1-(u-0.65)/0.35)
                    img=draw_box(img,box_rect_in(view,VIEWS[nxt]),ba)
                done=True; break
        if not done:
            if 24.4<=g<26.4:
                img=base(VIEWS[3]); mx,my=mom_screen(VIEWS[3])
                alpha=min(1,(g-24.4)/0.35,(26.4-g)/0.3+0.001)
                img=draw_arrow(img,mx,my,max(0,alpha),ease(min(1,(g-24.4)/0.45)))
            else:
                u=ease(min(1,max(0,(g-26.4)/(DUR-26.4)))); f=1-0.06*u
                x,y,w,h=VIEWS[3]; view=(MOM[0]-(MOM[0]-x)*f,MOM[1]-(MOM[1]-y)*f,w*f,h*f)
                img=base(view)
    if black>0: img=Image.blend(img,Image.new("RGB",(W,H),(0,0,0)),min(1,black))
    return img
if __name__=='__main__':
    out=sys.argv[1]
    ai_dur=7.0; seg_dur=DUR-ai_dur; n=round(seg_dur*FPS)
    ass=os.path.join(os.path.dirname(os.path.abspath(__file__)),'subtitles_opening_vert_en.ass')
    # two-pass via temp seg file to keep filter simple
    seg=out+'.seg.mp4'
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
         "-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-r",str(FPS),seg]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(n):
            g=ai_dur+i/FPS; p.stdin.write(frame_global(g).tobytes())
            if i%300==0: print('seg',i,n,flush=True)
    finally: p.stdin.close()
    print('seg rc',p.wait(),flush=True)
    audio=os.path.expanduser("assets/opening_v5k_en.wav")
    # AI clip (7s, upscale lanczos, fps60) + seg, burn en subtitles, audio delayed 0.1s
    filt=(f"[0:v]trim=0:{ai_dur},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p[ai];"
          f"[1:v]format=yuv420p[sg];[ai][sg]concat=n=2:v=1:a=0,subtitles='{ass}':force_style='FontName=Noto Sans CJK SC'[v];"
          f"[2:a]aresample=48000,adelay=100|100,apad,atrim=0:{DUR},asetpts=PTS-STARTPTS[a]")
    cmd2=["ffmpeg","-y","-v","error","-i",AI,"-i",seg,"-i",audio,"-filter_complex",filt,
          "-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-r",str(FPS),
          "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",out]
    print(' '.join(cmd2),flush=True)
    r=subprocess.run(cmd2); print('final rc',r.returncode)
    if r.returncode==0: os.remove(seg)
