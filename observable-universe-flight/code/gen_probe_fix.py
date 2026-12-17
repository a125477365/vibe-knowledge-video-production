import sys, math
sys.path.insert(0,'./script')
import gen_full_v1 as G
import numpy as np
G.LABELSETS['none']=dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0)
LY=G.LY; AU=G.AU
ARB=[0.2,0.9,0.39]
# (key, body,parent,R, dir, r_factor, labels, waypoints, extra_sets)
P=[]
for ax,d in [('x',[1,0,0]),('y',[0,1,0]),('z',[0,0,1])]:
    P.append((f'solar_{ax}','Sol','Sol',AU,d,95,'solar',G.WP_PLANET,
              ['Show Orbits','Set ShowOrbitsDwarfPlanets true','Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2']))
for rf in [3.75,1.5,0.8,0.45]:
    P.append((f'm31_{rf}','M 31','Milky Way',110000*LY,G.S.get('m31_dir',ARB),rf,'none',
              [('仙女座星系','M 31','(1.0,0.9,0.6,1.0)')],['Hide Orbits','Set DSOBrightness 2.0']))
P.append(('orion_wp','M 42','Milky Way',12*LY,ARB,4.0,'none',
          [('猎户座大星云','M 42','(1.0,0.9,0.6,1.0)')],['Hide Orbits','Set DSOBrightness 2.5','Set ExposureComp 0.5']))
P.append(('eagle_wp','M 16','Milky Way',35*LY,ARB,2.0,'none',
          [('鹰状星云','M 16','(1.0,0.9,0.6,1.0)')],['Hide Orbits','Set DSOBrightness 2.5','Set ExposureComp 0.5']))
for rf in [30,80]:
    P.append((f'proxima_{rf}','Proxima','Milky Way',107280,ARB,rf,'none',
              [('比邻星','Proxima','(1.0,0.8,0.6,1.0)')],
              ['Hide Orbits','Set LensFlareBright 2.5','Set PseudoFlareBright 2.0','Set PointFlareBright 3.0','Set BloomBright 0.9','Set ExposureComp 0.5','Set DSOBrightness 1.0']))
for rf,mag in [(180,7),(2000,10),(6000,12),(20000,14)]:
    P.append((f'lani_{rf}','Milky Way','Milky Way',50000*LY,G.S.get('mw_dir',ARB),rf,'none',
              [('银河系','Milky Way','(0.6,0.9,1.0,1.0)')],
              ['Hide Orbits',f'Set GalaxyMagnLimit {mag}','Set DSOBrightness 3.0','Set PointOverbright 3.0','Set ExposureComp 0.5',
               'Set LensFlareBright 1.2','Set PseudoFlareBright 1.2','Set PointFlareBright 1.5','Set BloomBright 0.4']))
L=[]
for i,(key,body,parent,R,d,rf,labels,wp,extra) in enumerate(P):
    shot=G.Shot(key,body,parent,R,ARB,labels=labels,
                pullback=dict(T=3.5,r0=rf,r1=rf,dir=list(G.norm(d)),state='probe'))
    shot.preroll=1.0
    L+=G.header(labels,wp)+extra+['','ClearSplinePaths',f'SplinePath "probe_{key}" {{',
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
    L+=['}','}',f'Select "probe_{key}"','Goto { Time 0 }',f'PlaySplinePath "probe_{key}"','Wait 4.50','']
    print(i,key)
open('se_full_v2/probe_fix.se','w').write('\n'.join(L)+'\n')
print('total_spline_s',len(P)*4.5)
