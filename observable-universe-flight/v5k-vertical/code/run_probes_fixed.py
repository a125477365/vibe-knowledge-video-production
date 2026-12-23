import os,subprocess,time,glob,sys
BASE=r'G:\muse\universe-vertical'
log=open(os.path.join(BASE,'probe_fixed_log.txt'),'a',encoding='utf-8')
def L(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a); log.write(s+'\n'); log.flush(); print(s,flush=True)
queue=open(os.path.join(BASE,'probe_queue.txt'),encoding='utf-8').read().strip().splitlines()
link=os.path.expanduser(r'~\Documents\Cosmographic\SpaceEngine\video\flyby')
for line in queue:
    if not line.strip() or line.startswith('#'): continue
    script,need,dirname=line.strip().split('|'); need=int(need)
    target=os.path.join(BASE,dirname); os.makedirs(target,exist_ok=True)
    existing=len(glob.glob(os.path.join(target,'f*.jpg')))
    if existing>=need:
        L('skip done',script,existing); continue
    if existing>0:
        L('clear partial',dirname,existing)
        for f in glob.glob(os.path.join(target,'f*.jpg')): os.remove(f)
    subprocess.run(['cmd','/c','rmdir',link],capture_output=True)
    r=subprocess.run(['cmd','/c','mklink','/J',link,target],capture_output=True,text=True,errors='ignore')
    L('junction',target,r.returncode)
    open(os.path.join(BASE,'vert_mode.txt'),'w',encoding='utf-8').write(f'{script}|{need}|900|2160|3840|{target}')
    subprocess.run(['schtasks','/run','/tn','MuseVert'],capture_output=True)
    L('started',script)
    t0=time.time()
    while time.time()-t0<900:
        time.sleep(10)
        n=len(glob.glob(os.path.join(target,'f*.jpg')))
        if n>=need:
            time.sleep(8); L('done',script,len(glob.glob(os.path.join(target,'f*.jpg'))),'elapsed',round(time.time()-t0)); break
    else:
        L('timeout',script,len(glob.glob(os.path.join(target,'f*.jpg'))))
L('QUEUE_DONE')
log.close()
