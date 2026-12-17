import os,glob,subprocess,json
import numpy as np
from PIL import Image,ImageDraw
FR=r'<WORKDIR>\se_frames_flyby'
files=sorted(glob.glob(os.path.join(FR,'f*.jpg')))
print('frames',len(files),files[0],files[-1],Image.open(files[0]).size)
# per-second mean + diff on downscaled
means=[];diffs=[];prev=None
for i in range(0,len(files),24):
    im=np.asarray(Image.open(files[i]).resize((320,180)).convert('L'),dtype=float)
    means.append(round(float(im.mean()),2))
    diffs.append(0 if prev is None else round(float(np.abs(im-prev).mean()),2))
    prev=im
print('sec means first20',means[:20]);print('sec diffs first20',diffs[:20])
print('dark secs mean<2',[i for i,m in enumerate(means) if m<2][:50])
print('static secs diff<0.05',[i for i,d in enumerate(diffs) if 5<i and d<0.05][:80])
json.dump(dict(means=means,diffs=diffs),open(r'<WORKDIR>\full3_framediff.json','w'))
# start: first sec with diff>1 after sec2 (jump to spline start), refine frame
start_sec=137/24
print('start_sec approx',start_sec)
# encode 720p from start_sec*24, 1310s
start=137
pat=os.path.join(FR,'f%07d.jpg')
# determine numbering offset
first=int(os.path.basename(files[0])[1:8]);print('first num',first)
out=r'<WORKDIR>\full_single3_720p_20261217.mp4'
cmd=['ffmpeg','-y','-v','error','-framerate','24','-start_number',str(first+start),'-i',pat,
 '-frames:v',str(1310*24),'-vf','scale=1280:720','-c:v','libx264','-pix_fmt','yuv420p',
 '-crf','20','-preset','veryfast','-movflags','+faststart',out]
print(subprocess.run(cmd,capture_output=True,text=True).stderr[-500:])
print('encoded',out,os.path.getsize(out))
# overlay labels
out2=r'<WORKDIR>\full_single3_720p_labels_20261217.mp4'
r=subprocess.run(['python',r'<WORKDIR>\overlay_labels_full_win.py',out,out2,r'<WORKDIR>\timeline_full_single3.json','0'],capture_output=True,text=True)
print(r.stdout[-300:],r.stderr[-500:]);print('labels',out2,os.path.getsize(out2))
# QC sheet from labelled video
times=[0,8,20,32,45,70,95,120,160,230,300,380,450,500,560,630,720,820,920,1020,1120,1200,1260,1300]
thumbs=[]
for t in times:
    p=rf'<WORKDIR>\qc_full3_{t}.jpg'
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',out2,'-frames:v','1','-vf','scale=420:236',p])
    im=Image.open(p);d=ImageDraw.Draw(im);d.rectangle([0,0,90,22],fill=(0,0,0));d.text((4,4),f'{t//60}:{t%60:02d}',fill=(255,255,0));thumbs.append(im)
sheet=Image.new('RGB',(420*4,236*6))
for i,im in enumerate(thumbs):sheet.paste(im,((i%4)*420,(i//4)*236))
sheet.save(r'<WORKDIR>\qc_full3_sheet_20261217.jpg',quality=85)
print('sheet done')
