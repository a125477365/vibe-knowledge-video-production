import os,subprocess,sys,time,glob
BASE=r'G:\muse\universe-vertical'
FF=r'E:\miniconda3\Library\bin\ffmpeg.exe'
PY=r'E:\miniconda3\python.exe'
lang=sys.argv[1]  # zh|en
opening_dur='31.710' if lang=='zh' else '34.250'
log=open(os.path.join(BASE,f'pipeline_{lang}_log.txt'),'a',encoding='utf-8')
def L(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a); log.write(s+'\n'); log.flush(); print(s,flush=True)
def run(cmd,logname):
    L('RUN',logname)
    with open(os.path.join(BASE,logname),'w',encoding='utf-8',errors='ignore') as f:
        r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    L('EXIT',logname,r.returncode)
    return r.returncode
# HUD
huddir=os.path.join(BASE,f'hud_{lang}')
if len(glob.glob(os.path.join(huddir,'h*.png')))<5265:
    rc=run([PY,os.path.join(BASE,'code','gen_hud_vert.py'),lang,huddir],f'hud_{lang}_gen_log.txt')
    if rc!=0: L('HUD FAIL'); sys.exit(1)
L('hud count',len(glob.glob(os.path.join(huddir,'h*.png'))))
# chunks parallel
os.makedirs(os.path.join(BASE,'chunks'),exist_ok=True)
frames=os.path.join(BASE,f'frames_{lang}')
starts=[480,20222,39964,59706]; hudstarts=[0,1316,2632,3948]
offsets=['0.0000','329.0333','658.0667','987.1000']; counts=[19742,19742,19742,19744]
procs=[]
for i in range(4):
    out=os.path.join(BASE,'chunks',f'{lang}_chunk{i}.mp4')
    if os.path.exists(out) and os.path.getsize(out)>100_000_000:
        L('chunk skip',i,os.path.getsize(out)); continue
    ass=f"code/subtitles_vert_{lang}.ass"
    filt=f"[0:v][1:v]overlay=0:0,setpts=PTS+{offsets[i]}/TB,ass='{ass}',setpts=PTS-STARTPTS,format=yuv420p[v]"
    cmd=[FF,'-y','-framerate','60','-start_number',str(starts[i]),'-i',os.path.join(frames,'f%07d.jpg'),
         '-framerate','4','-start_number',str(hudstarts[i]),'-i',os.path.join(huddir,'h%05d.png'),
         '-frames:v',str(counts[i]),'-filter_complex',filt,'-map','[v]',
         '-c:v','h264_nvenc','-preset','fast','-rc','vbr','-cq','19','-b:v','0','-pix_fmt','yuv420p','-r','60','-an',out]
    lf=open(os.path.join(BASE,f'{lang}_chunk{i}_log.txt'),'w',encoding='utf-8',errors='ignore')
    p=subprocess.Popen(cmd,stdout=lf,stderr=subprocess.STDOUT)
    procs.append((i,p,lf)); L('chunk started',i,p.pid)
for i,p,lf in procs:
    rc=p.wait(); lf.close(); L('chunk done',i,rc,os.path.getsize(os.path.join(BASE,'chunks',f'{lang}_chunk{i}.mp4')) if os.path.exists(os.path.join(BASE,'chunks',f'{lang}_chunk{i}.mp4')) else 0)
    if rc!=0: L('CHUNK FAIL',i); sys.exit(1)
# mux
os.makedirs(os.path.join(BASE,'out'),exist_ok=True)
concat=os.path.join(BASE,f'{lang}_concat.txt')
with open(concat,'w',encoding='utf-8') as f:
    f.write(f"file '{BASE}\\opening_{lang}.mp4'\n")
    for i in range(4): f.write(f"file '{BASE}\\chunks\\{lang}_chunk{i}.mp4'\n")
out=os.path.join(BASE,'out',f'{lang}_vert_v5k.mp4')
filt=(f"[1:a]aresample=48000,apad,atrim=0:{opening_dur},asetpts=PTS-STARTPTS[ta];"
      f"[2:a]aresample=48000,apad,atrim=0:1316.160,asetpts=PTS-STARTPTS[ma];"
      f"[ta][ma]concat=n=2:v=0:a=1[a]")
cmd=[FF,'-y','-f','concat','-safe','0','-i',concat,
     '-i',os.path.join(BASE,f'opening_{lang}.mp4'),
     '-i',os.path.join(BASE,'audio',f'narration_{lang}.m4a'),
     '-filter_complex',filt,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',
     '-movflags','+faststart',out]
rc=run(cmd,f'{lang}_mux_log.txt')
L('MUXDONE',rc,os.path.getsize(out) if os.path.exists(out) else 0)
log.close()
