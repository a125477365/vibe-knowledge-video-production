import os,subprocess,time,glob,sys
BASE=r'G:\muse\universe-vertical'
script,need,dirname=sys.argv[1],int(sys.argv[2]),sys.argv[3]
log=open(os.path.join(BASE,'record_log.txt'),'a',encoding='utf-8')
def L(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a); log.write(s+'\n'); log.flush(); print(s,flush=True)
target=os.path.join(BASE,dirname); os.makedirs(target,exist_ok=True)
existing=len(glob.glob(os.path.join(target,'f*.jpg')))
L('record start',script,'need',need,'existing',existing)
if existing>=need:
    L('skip done'); log.close(); sys.exit(0)
if existing>0:
    L('clear partial',existing)
    for f in glob.glob(os.path.join(target,'f*.jpg')): os.remove(f)
link=os.path.expanduser(r'~\Documents\Cosmographic\SpaceEngine\video\flyby')
subprocess.run(['cmd','/c','rmdir',link],capture_output=True)
r=subprocess.run(['cmd','/c','mklink','/J',link,target],capture_output=True,text=True,errors='ignore')
L('junction',target,r.returncode)
open(os.path.join(BASE,'vert_mode.txt'),'w',encoding='utf-8').write(f'{script}|{need}|7200|2160|3840|{target}')
subprocess.run(['schtasks','/run','/tn','MuseVert'],capture_output=True)
L('ell started')
t0=time.time(); last=0
while time.time()-t0<7800:
    time.sleep(30)
    n=len(glob.glob(os.path.join(target,'f*.jpg')))
    if n!=last:
        L('progress',n,'elapsed',round(time.time()-t0),'fps_wall',round(n/max(1,time.time()-t0),1)); last=n
    if n>=need:
        time.sleep(10); L('RECORD_QUEUE_DONE',script,len(glob.glob(os.path.join(target,'f*.jpg'))),'elapsed',round(time.time()-t0)); break
else:
    L('RECORD_TIMEOUT',last)
log.close()
