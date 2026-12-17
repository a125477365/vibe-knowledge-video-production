import os,glob,subprocess,json
import numpy as np
from PIL import Image,ImageDraw
FR=r'<WORKDIR>\se_frames_flyby'
files=sorted(glob.glob(os.path.join(FR,'f*.jpg')))
print('frames',len(files),files[0],files[-1],Image.open(files[0]).size,flush=True)
means=[];diffs=[];prev=None
for i in range(0,len(files),24):
    im=np.asarray(Image.open(files[i]).resize((320,180)).convert('L'),dtype=float)
    means.append(round(float(im.mean()),2))
    diffs.append(0 if prev is None else round(float(np.abs(im-prev).mean()),2))
    prev=im
print('sec means first25',means[:25]);print('sec diffs first25',diffs[:25])
print('dark secs mean<2',[i for i,m in enumerate(means) if m<2])
print('static secs diff<0.05',[i for i,d in enumerate(diffs) if 5<i and d<0.05])
json.dump(dict(means=means,diffs=diffs),open(r'<WORKDIR>\full4_framediff.json','w'))
cand=[(diffs[i],i) for i in range(1,min(16,len(diffs)))]
jump_sec=max(cand)[1];print('jump_sec',jump_sec,'diff',max(cand)[0])
prev=None;best=(0,jump_sec*24)
for i in range(max(0,(jump_sec-1)*24),min(len(files),(jump_sec+1)*24)):
    im=np.asarray(Image.open(files[i]).resize((320,180)).convert('L'),dtype=float)
    if prev is not None:
        dd=float(np.abs(im-prev).mean())
        if dd>best[0]:best=(dd,i)
    prev=im
start=best[1];print('start_frame_idx',start,'diff',round(best[0],2))
first=int(os.path.basename(files[0])[1:8]);print('first num',first)
pat=os.path.join(FR,'f%07d.jpg')
out=r'<WORKDIR>\full_single4_720p_20261217.mp4'
cmd=['ffmpeg','-y','-v','error','-framerate','24','-start_number',str(first+start),'-i',pat,
 '-frames:v',str(1214*24),'-vf','scale=1280:720','-c:v','libx264','-pix_fmt','yuv420p',
 '-crf','20','-preset','veryfast','-movflags','+faststart',out]
r=subprocess.run(cmd,capture_output=True,text=True)
print(r.stderr[-500:]);print('encoded',out,os.path.getsize(out),flush=True)
out2=r'<WORKDIR>\full_single4_720p_labels_20261217.mp4'
r=subprocess.run(['python',r'<WORKDIR>\overlay_labels_full_win.py',out,out2,r'<WORKDIR>\timeline_full_single4.json','0'],capture_output=True,text=True)
print(r.stdout[-300:],r.stderr[-500:]);print('labels',out2,os.path.getsize(out2),flush=True)
times=[0,8,20,32,45,70,95,120,160,230,300,380,450,500,560,630,720,820,920,1020,1080,1120,1150,1180,1200,1210]
thumbs=[]
for t in times:
    p=rf'<WORKDIR>\qc_full4_{t}.jpg'
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',out2,'-frames:v','1','-vf','scale=420:236',p])
    im=Image.open(p);d=ImageDraw.Draw(im);d.rectangle([0,0,90,22],fill=(0,0,0));d.text((4,4),f'{t//60}:{t%60:02d}',fill=(255,255,0));thumbs.append(im)
cols=4;rowsn=(len(thumbs)+cols-1)//cols
sheet=Image.new('RGB',(420*cols,236*rowsn))
for i,im in enumerate(thumbs):sheet.paste(im,((i%cols)*420,(i//cols)*236))
sheet.save(r'<WORKDIR>\qc_full4_sheet_20261217.jpg',quality=85)
print('sheet done')
