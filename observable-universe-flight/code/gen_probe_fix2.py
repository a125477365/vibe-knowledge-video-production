import sys
sys.path.insert(0,'./script')
import gen_full_v2 as G
import numpy as np
LY=G.LY; AU=G.AU; ARB=[0.2,0.9,0.39]; se=G.S['earth']
G.LABELSETS['galaxy_only']=dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=1,Clusters=0,DwarfPlanets=0)
G.LABELSETS['nebula_only']=dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=1,Galaxies=0,Clusters=0,DwarfPlanets=0)
P=[]
dirs=[('x',[1,0,0]),('y',[0,1,0]),('z',[0,0,1]),('negse',list(-G.norm(se))),
      ('csez',list(G.norm(np.cross(se,[0,0,1])))),('csex',list(G.norm(np.cross(se,[1,0,0]))))]
for ax,d in dirs:
    P.append((f'solar_{ax}','Sol','Sol',AU,d,95,'solar',G.WP_PLANET,
              ['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2']))
for rf in [2.0,1.0,0.6,0.35]:
    P.append((f'm31_{rf}','M 31','Milky Way',110000*LY,G.S.get('m31_dir',ARB),rf,'galaxy_only',[],
              ['Set GalaxyMagnLimit -5']))
for key,body,R,rf in [('orion4','M 42',12*LY,4),('orion2','M 42',12*LY,2),
                      ('eagle2','M 16',35*LY,2),('eagle1','M 16',35*LY,1)]:
    P.append((key,body,'Milky Way',R,ARB,rf,'nebula_only',[],['Set NebulaMagnLimit 0']))
for rf in [30,60]:
    P.append((f'proxima_{rf}','Proxima','Milky Way',107280,ARB,rf,'none',[],G.FLARE_HI))
for rf in [600,2000,6000,20000]:
    P.append((f'lani_{rf}','Milky Way','Milky Way',50000*LY,G.S.get('mw_dir',ARB),rf,'none',[],[]))
L=[]
for i,(key,body,parent,R,d,rf,labels,wp,extra) in enumerate(P):
    shot=G.Shot(key,body,parent,R,ARB,labels=labels,extras=extra,
                pullback=dict(T=3.5,r0=rf,r1=rf,dir=list(G.norm(d)),state='probe'))
    shot.preroll=1.0
    L+=G.header(labels,wp,extra)+['','ClearSplinePaths',f'SplinePath "probe2_{key}" {{',
        f'Body "{body}"',f'Parent "{parent}"','SyncRot false','Duration 4.50',
        'PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
    p0=shot.pos(-1.0); q0=shot.quat(-1.0,p0)
    L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
    L.append('SplineData {'); pq=None
    for j in range(23):
        tt=min(j*0.2,4.5); t=tt-1.0; p=shot.pos(t); q=shot.quat(t,p)
        if pq is not None and np.dot(q,pq)<0: q=-q
        pq=q; pp=p/G.PC
        L.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
    L+=['}','}',f'Select "probe2_{key}"','Goto { Time 0 }',f'PlaySplinePath "probe2_{key}"','Wait 4.50','']
    print(i,key)
open('se_full_v2/probe_fix2.se','w').write('\n'.join(L)+'\n')
print('scenes',len(P),'spline_s',len(P)*4.5)
