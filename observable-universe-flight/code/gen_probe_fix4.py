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
              ['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2'],list(-G.norm(d))))
P.append(('proxima40_low','Proxima','Milky Way',107280,ARB,40,'star_only',[],
  ['Set LensFlareBright 0.8','Set PseudoFlareBright 0.2','Set PointFlareBright 2.0','Set BloomBright 0.3','Set StarMagnLimit 0'],None))
for key,body,R,rf in [('omega1','NGC 5139',86*LY,1.0),('omega06','NGC 5139',86*LY,0.6),
  ('galc1','Milky Way Central Black Hole',50*LY,1.0),('galc06','Milky Way Central Black Hole',50*LY,0.6),
  ('lagoon14','M 8',55*LY,1.4)]:
    P.append((key,body,'Milky Way',R,ARB,rf,'nebula_only',[],['Set NebulaMagnLimit 0','Set ClusterMagnLimit 0','Set DSOBrightness 1.5'],None))
for key,body,R,rf in [('local2','M 31',110000*LY,2.0),('local16','M 31',110000*LY,1.6),
  ('m87_2','M 87',60000*LY,2.0),('m87_375','M 87',60000*LY,3.75)]:
    P.append((key,body,'Milky Way',R,ARB,rf,'galaxy_only',[],['Set GalaxyMagnLimit -5'],None))
L=[]
for i,(key,body,parent,R,d,rf,labels,wp,extra,aim) in enumerate(P):
    pb=dict(T=3.5,r0=rf,r1=rf,dir=list(G.norm(d)),state='probe')
    if aim: pb['aim']=aim
    shot=G.Shot(key,body,parent,R,ARB,labels=labels,extras=extra,pullback=pb)
    shot.preroll=1.0
    L+=G.header(labels,wp,extra)+['','ClearSplinePaths',f'SplinePath "probe4_{key}" {{',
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
    L+=['}','}',f'Select "probe4_{key}"','Goto { Time 0 }',f'PlaySplinePath "probe4_{key}"','Wait 4.50','']
    print(i,key)
# goto sol scene
L+=G.header('solar',G.WP_PLANET,['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2'])
L+=['Select "Sol"','Goto { Time 0 DistRad 20000 Lat 65 Lon 0 }','Center { Time 0 }','Wait 4.50','']
print(len(P),'goto_sol')
open('se_full_v2/probe_fix4.se','w').write('\n'.join(L)+'\n')
print('scenes',len(P)+1)
