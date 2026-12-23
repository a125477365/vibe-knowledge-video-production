import os,sys
BASE=r'G:\muse\universe-vertical'
sys.path.insert(0,os.path.join(BASE,'code'))
lang=sys.argv[1]; outp=sys.argv[2]
os.environ['HUD_TIMELINE']=os.path.join(BASE,'code','timeline_v4.json')
os.environ['HUD_MW_IMG']=os.path.join(BASE,'assets','milkyway_reconstruction.jpg')
os.environ['PHOTO_SCHEDULE']=os.path.join(BASE,'code',f'photo_overlays_v5k_{lang}.json')
os.environ['PHOTO_DIR']=os.path.join(BASE,'photos_v4')
mod=__import__(f'overlay_vert_{lang}')
Hud,Timeline=mod.Hud,mod.Timeline
from multiprocessing import Pool
N=5265
def work(args):
    k0,k1=args
    hud=Hud(Timeline(),3840)
    for k in range(k0,k1):
        ov,st=hud.overlay(k/4.0)
        ov.save(os.path.join(outp,f'h{k:05d}.png'),compress_level=1)
        hud._overlay_cache.clear()
    return k1-k0
if __name__=='__main__':
    os.makedirs(outp,exist_ok=True)
    workers=16; chunk=max(1,N//(workers*4))
    jobs=[(s,min(s+chunk,N)) for s in range(0,N,chunk)]
    done=0
    with Pool(workers) as pool:
        for c in pool.imap_unordered(work,jobs):
            done+=c; print(f'{done}/{N}',flush=True)
    print('HUDPNGDONE',lang,N,flush=True)
