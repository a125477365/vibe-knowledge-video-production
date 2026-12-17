import sys
sys.path.insert(0,'./script')
import gen_full_v2 as G
import numpy as np
LY=G.LY; AU=G.AU; ARB=[0.2,0.9,0.39]; se=np.array(G.S['earth'],float); se=se/np.linalg.norm(se)
G.LABELSETS['galaxy_only']=dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=1,Clusters=0,DwarfPlanets=0)
G.LABELSETS['nebula_only']=dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=1,Galaxies=0,Clusters=0,DwarfPlanets=0)
G.LABELSETS['star_only']=dict(Planets=0,Moons=0,Suns=1,Stars=1,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0)
FLARE_MOD=['Set LensFlareBright 1.2','Set PseudoFlareBright 1.2','Set PointFlareBright 1.5','Set BloomBright 0.4','Set ExposureComp 0.0','Set StarMagnLimit 0']
P=[]
cands=[('csez',np.cross(se,[0,0,1])),('csex',np.cross(se,[1,0,0])),('csey',np.cross(se,[0,1,0])),
       ('x',[1,0,0]),('y',[0,1,0]),('z',[0,0,1])]
for ax,d in cands:
    P.append((f'solare_{ax}','Earth','Sol',AU,list(G.norm(d)),95,'solar',G.WP_PLANET,
              ['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2'],list(se)))
for rf in [20,40,80]:
    P.append((f'proxima_{rf}','Proxima','Milky Way',107280,ARB,rf,'star_only',[],FLARE_MOD,None))
for rf in [1.4,1.2]:
    P.append((f'm31_{rf}','M 31','Milky Way',110000*LY,G.S.get('m31_dir',ARB),rf,'galaxy_only',[],['Set GalaxyMagnLimit -5'],None))
for rf,mag in [(3000,9),(6000,9)]:
    P.append((f'lani_{rf}m{mag}','Milky Way','Milky Way',50000*LY,G.S.get('mw_dir',ARB),rf,'none',[],
              [f'Set GalaxyMagnLimit {mag}','Set DSOBrightness 1.5','Set PointOverbright 1.5'],None))
P.append(('lani_label','Milky Way','Milky Way',50000*LY,G.S.get('mw_dir',ARB),6000,'galaxy_only',[],['Set GalaxyMagnLimit -5'],None))
for key,body,R,rf in [('horsehead','Horsehead Nebula',3.5*LY,3.0),('lagoon','M 8',55*LY,2.2),
                      ('omega','NGC 5139',86*LY,2.2),('galcenter','Milky Way Central Black Hole',50*LY,2.2)]:
    P.append((key,body,'Milky Way',R,ARB,rf,'nebula_only',[],['Set NebulaMagnLimit 0','Set ClusterMagnLimit 0'],None))
P.append(('local3','M 31','Milky Way',110000*LY,G.S.get('m31_dir',ARB),3,'galaxy_only',[],['Set GalaxyMagnLimit -5'],None))
P.append(('m87_1','M 87','Milky Way',60000*LY,ARB,1.0,'galaxy_only',[],['Set GalaxyMagnLimit -5'],None))
L=[]
for i,(key,body,parent,R,d,rf,labels,wp,extra,aim) in enumerate(P):
    pb=dict(T=3.5,r0=rf,r1=rf,dir=list(G.norm(d)),state='probe')
    if aim: pb['aim']=aim
    shot=G.Shot(key,body,parent,R,ARB,labels=labels,extras=extra,pullback=pb)
    shot.preroll=1.0
    L+=G.header(labels,wp,extra)+['','ClearSplinePaths',f'SplinePath "probe3_{key}" {{',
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
    L+=['}','}',f'Select "probe3_{key}"','Goto { Time 0 }',f'PlaySplinePath "probe3_{key}"','Wait 4.50','']
    print(i,key)
# goto sol scene
L+=G.header('solar',G.WP_PLANET,['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2'])
L+=['Select "Sol"','Goto { Time 0 DistRad 20000 Lat 65 Lon 0 }','Center { Time 0 }','Wait 4.50','']
print(len(P),'goto_sol')
open('se_full_v2/probe_fix3.se','w').write('\n'.join(L)+'\n')
print('scenes',len(P)+1)
