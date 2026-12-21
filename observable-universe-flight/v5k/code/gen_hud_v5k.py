import os,sys
sys.path.insert(0,r'D:\muse2\v4prod\v4')
lang=sys.argv[1]; outp=sys.argv[2]
os.environ['PHOTO_SCHEDULE']=rf'D:\muse2\v4prod\v4\photo_overlays_v5k_{lang}.json'
os.environ['PHOTO_DIR']=r'D:\muse2\v4prod\photos_v4'
os.environ['MOM_AI_IMG']=r'D:\muse2\v4prod\photos_v4\MoMz14AI.png'
os.environ['HUD_MW_IMG']=r'D:\muse2\taskD\milkyway_reconstruction.jpg'
mod=__import__(f'overlay_v5_{lang}')
Hud,Timeline=mod.Hud,mod.Timeline
from multiprocessing import Pool
N=5265  # ceil(1316.160*4)
def work(args):
    k0,k1=args
    hud=Hud(Timeline(),2160)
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
    print('HUDPNGDONE',N,flush=True)
