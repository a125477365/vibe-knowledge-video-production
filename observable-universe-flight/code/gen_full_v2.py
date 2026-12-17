import math, json, os
import numpy as np
BASE = '.'
OUT=f'{BASE}/se_full_v2'
import os as _os; _os.makedirs(OUT,exist_ok=True)
# sun_dirs from v1
S=json.load(open(f'{BASE}/se_full_v1/sun_dirs.json'))
PC=3.085677581e13; C=299792.458; AU=1.495978707e8; LY=9.4607e12
# sun directions fitted from scans (filled after scan analysis; jupiter from v43)
S.setdefault('jupiter',[-0.4133,0.8789,0.2382])
def norm(v): v=np.array(v,float); return v/np.linalg.norm(v)
def smooth(x): x=min(max(x,0.0),1.0); return x*x*(3-2*x)
def hermite(x,m0,m1):
    return (x**3-2*x**2+x)*m0+(-2*x**3+3*x**2)+(x**3-x**2)*m1
class Shot:
    # polar spline in (s,u) plane, radii in body radii
    def __init__(self,key,body,parent,R,s,Tc=0,r0=11,Tapp=3.5,Torb=12,Tdep=10,Rend=77,
                 a=6.05,e=0.289,sun_blend=0.5,fwd_blend=True,phi_cruise0=-55.0,labels='planet',earth_ly=(0,0),pullback=None,rapp=11.0,extras=None):
        self.__dict__.update(locals()); del self.self
        self.s=norm(s); self.u=norm(np.cross(self.s,[0,0,1.0])); self.w=np.cross(self.u,self.s); self.n=norm(np.cross(self.s,self.u))
        self.T= Tc+Tapp+Torb+Tdep if not pullback else pullback['T']
        self.preroll=8.0
    def er(self,phi): return self.a*(1-self.e**2)/(1+self.e*math.cos(math.radians(phi)))
    def ma(self,nu_deg):
        nu=math.radians(nu_deg); E=2*math.atan(math.sqrt((1-self.e)/(1+self.e))*math.tan(nu/2)); return E-self.e*math.sin(E)
    def pos(self,t):
        if t<0:
            p0=self.pos(0.0); return p0*math.exp(-0.004*t)
        if self.pullback:
            pb=self.pullback; x=min(max(t/pb['T'],0),1)
            r=pb['r0']*(pb['r1']/pb['r0'])**(x**pb.get('pow',1.2))
            d=norm(pb['dir'])
            if 'dir1' in pb:
                d1=norm(pb['dir1']); d=norm(d*(1-smooth(x))+d1*smooth(x))
            return r*d*self.R
        if t<self.Tc:
            x=t/self.Tc if self.Tc else 1
            # log r hermite, end slope matches approach dr/dt
            dlog=math.log(self.rapp)-math.log(self.r0)
            m1=((self.er(0)-self.rapp)*0.5/self.Tapp)*self.Tc/(self.rapp*dlog) if self.Tc and dlog else 0
            logr=math.log(self.r0)+dlog*hermite(x,0.7,m1)
            dphi=(-24.0)-self.phi_cruise0
            phi=self.phi_cruise0+dphi*hermite(x,0.2,(7.2/self.Tapp)*self.Tc/dphi)
            ph=math.radians(phi); return math.exp(logr)*(math.cos(ph)*self.s+math.sin(ph)*self.u)*self.R
        t2=t-self.Tc
        if t2<self.Tapp:
            x=t2/self.Tapp
            r=self.rapp+(self.er(0)-self.rapp)*(-1.5*x**3+2*x**2+0.5*x)
            phi=-24.0+24.0*(1.4*x**3-0.7*x**2+0.3*x)
            ph=math.radians(phi); return r*(math.cos(ph)*self.s+math.sin(ph)*self.u)*self.R
        t3=t2-self.Tapp
        if t3<=self.Torb:
            ma0,ma1=self.ma(0),self.ma(180); M=ma0+(ma1-ma0)*t3/self.Torb
            lo,hi=0.0,180.0
            for _ in range(60):
                mid=(lo+hi)/2
                if self.ma(mid)<M: lo=mid
                else: hi=mid
            phi=(lo+hi)/2; ph=math.radians(phi)
            return self.er(phi)*(math.cos(ph)*self.s+math.sin(ph)*self.u)*self.R
        t4=t3-self.Torb; x=min(t4/self.Tdep,1)
        r=self.er(180)*math.exp(math.log(self.Rend/self.er(180))*x**2)
        phi=180.0+38.0*(1-math.exp(-2.2*x))/(1-math.exp(-2.2))
        ph=math.radians(phi)
        return (r*(math.cos(ph)*self.s+math.sin(ph)*self.u)+3.0*x*x*self.w)*self.R
    def vel(self,t):
        dt=0.01; return (self.pos(t+dt)-self.pos(t-dt))/(2*dt)
    def aim(self,t,p):
        if self.pullback:
            pb=self.pullback
            jd=-p/np.linalg.norm(p)
            base=norm(pb['aim']) if 'aim' in pb else jd
            if 'aim1' in pb:
                xx=min(max(t/pb['T'],0),1); base=norm(base*(1-smooth(xx))+norm(pb['aim1'])*smooth(xx))
            f=smooth((t-pb['T']*pb.get('fwd_from',2.0))/max(pb['T']*(1-pb.get('fwd_from',2.0)),0.1)) if pb.get('fwd_from',2.0)<1 else 0
            if f>0:
                v=self.vel(t); v/=np.linalg.norm(v); base=norm(base*(1-f)+v*f)
            return base
        jd=-p/np.linalg.norm(p)
        t_apo=self.Tc+self.Tapp+self.Torb
        f=smooth((t-(t_apo-2.0))/min(4.0,self.Tdep+2.0))
        aim=norm(jd*(1-self.sun_blend*f)+self.s*(self.sun_blend*f))
        f_fwd=smooth((t-(self.T-2.5))/2.5) if self.fwd_blend else 0
        if f_fwd>0:
            v=self.vel(t); v/=np.linalg.norm(v); aim=norm(aim*(1-f_fwd)+v*f_fwd)
        return aim
    def quat(self,t,p):
        f=self.aim(t,p); up=self.n.copy()
        r=np.cross(f,up); r/=np.linalg.norm(r)
        yaw=math.radians(3.0); f=norm(math.cos(yaw)*f+math.sin(yaw)*r)
        r=norm(np.cross(f,up)); up2=np.cross(r,f)
        m=np.column_stack([r,up2,-f]); tr=np.trace(m)
        if tr>0:
            Sq=math.sqrt(tr+1)*2; q=np.array([0.25*Sq,(m[2,1]-m[1,2])/Sq,(m[0,2]-m[2,0])/Sq,(m[1,0]-m[0,1])/Sq])
        else:
            i=np.argmax(np.diag(m))
            if i==0:
                Sq=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=np.array([(m[2,1]-m[1,2])/Sq,0.25*Sq,(m[0,1]+m[1,0])/Sq,(m[0,2]+m[2,0])/Sq])
            elif i==1:
                Sq=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=np.array([(m[0,2]-m[2,0])/Sq,(m[0,1]+m[1,0])/Sq,0.25*Sq,(m[1,2]+m[2,1])/Sq])
            else:
                Sq=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=np.array([(m[1,0]-m[0,1])/Sq,(m[0,2]+m[2,0])/Sq,(m[1,2]+m[2,1])/Sq,0.25*Sq])
        return q/np.linalg.norm(q)
    def state(self,t):
        if self.pullback: return self.pullback.get('state','拉远回眸')
        if t<self.Tc: return '巡航'
        if t<self.Tc+self.Tapp: return '接近'
        if t<self.Tc+self.Tapp+self.Torb: return '掠过'
        return '回眸远离'
LABELSETS={
 'planet':dict(Planets=1,Moons=1,Suns=1,Stars=0,Nebulae=1,Galaxies=1,Clusters=0,DwarfPlanets=0),
 'solar':dict(Planets=1,Moons=0,Suns=1,Stars=0,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0),
 'none':dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0),
 'star':dict(Planets=0,Moons=0,Suns=1,Stars=1,Nebulae=1,Galaxies=0,Clusters=0,DwarfPlanets=0),
 'nebula':dict(Planets=0,Moons=0,Suns=0,Stars=1,Nebulae=1,Galaxies=0,Clusters=1,DwarfPlanets=0),
 'galaxy':dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=1,Clusters=0,DwarfPlanets=0),
 'mw':dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0),
 'galaxy_only':dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=0,Galaxies=1,Clusters=0,DwarfPlanets=0),
 'nebula_only':dict(Planets=0,Moons=0,Suns=0,Stars=0,Nebulae=1,Galaxies=0,Clusters=1,DwarfPlanets=0),
 'star_only':dict(Planets=0,Moons=0,Suns=1,Stars=1,Nebulae=0,Galaxies=0,Clusters=0,DwarfPlanets=0),
}
def header(labels,waypoints,extras=None):
    ls=LABELSETS[labels]; L=['Date "1982.03.31 00:00:00"','StartTime','TimeScale 1','PauseMusic','FOV 45',
    'HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels',
    'Set LabelsSize 1.3','Set MarkersSize 1.2']
    for k,v in ls.items(): L.append(f'Set ShowLabels{k} {"true" if v else "false"}')
    for k in ['Asteroids','Comets','Barycenters','DwarfMoons']:
        L.append(f'Set ShowLabels{k} false')
    L+=['Set ShowConstelLabels false',
        f'Set ShowOrbitsPlanets {"true" if labels in ("planet","solar") else "false"}',
        f'Set ShowOrbitsMoons {"true" if labels=="planet" else "false"}']
    for k in ['DwarfPlanets','Asteroids','Comets','Suns','Barycenters']:
        L.append(f'Set ShowOrbits{k} false')
    L+=['Set LensFlareBright 1.2','Set PseudoFlareBright 1.2','Set PointFlareBright 1.5',
        'Set BloomBright 0.4','Set ExposureComp 0.0','Set DSOBrightness 1.0','Set GalaxyMagnLimit 7',
        'Set PointOverbright 1.0','Set NebulaMagnLimit 7','Set ClusterMagnLimit 7','Set StarMagnLimit 7','ClearWaypoints','Set ShowLabelsWaypoints true',
        'Show Orbits' if labels=='solar' else 'Hide Orbits']
    if labels=='solar': L.append('Set ShowOrbitsDwarfPlanets true')
    if extras: L+=extras
    for name,parent,color in waypoints:
        L.append(f'Waypoint "{name}" {{ Parent "{parent}" Pos (0, 0, 0) Label true Visible true LabelColor {color} }}')
    return L
WP_PLANET=[('太阳','Sol','(1.0, 0.9, 0.4, 1.0)'),('地球','Earth','(0.6, 0.9, 1.0, 1.0)')]
def write_shot(idx,shot,waypoints):
    name=f'fullv1_{idx:02d}_{shot.key}'
    Ttot=shot.preroll+shot.T
    L=header(shot.labels,waypoints,getattr(shot,'extras',None))+['','ClearSplinePaths',f'SplinePath "{name}" {{',
      f'Body "{shot.body}"',f'Parent "{shot.parent}"','SyncRot false',f'Duration {Ttot:.2f}',
      'PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
    p0=shot.pos(-shot.preroll); q0=shot.quat(-shot.preroll,p0)
    L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
    L.append('SplineData {'); pq=None
    n=int(Ttot/0.2)
    for i in range(n+1):
        tt=min(i*0.2,Ttot); t=tt-shot.preroll; p=shot.pos(t); q=shot.quat(t,p)
        if pq is not None and np.dot(q,pq)<0: q=-q
        pq=q; pp=p/PC
        L.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
    L+=['}','}',f'Select "{name}"','Goto { Time 0 }',f'PlaySplinePath "{name}"',f'Wait {Ttot:.2f}']
    fn=f'seg{idx:02d}_{shot.key}.se'
    open(f'{OUT}/{fn}','w').write('\n'.join(L)+'\n')
    return fn
ARB=[0.2,0.9,0.39]
def build():
    shots=[]
    # Earth departure: pullback-like polar handled as custom pullback dir=-s+lat, aim jd->sun blend via aim vector
    se=S['earth']
    shots.append((Shot('earth','Earth','Sol',6371,se,labels='planet',earth_ly=(0,0.00004),
        pullback=dict(T=20.4,r0=3.0,r1=55,dir=list(norm(-norm(se)+0.55*norm(np.cross(norm(se),[0,0,1])))),state='回眸远离')),WP_PLANET))
    shots.append((Shot('moon','Moon','Earth',1737,S.get('moon',se),Tc=6,r0=800,Tapp=3,Torb=5,Tdep=3.3,Rend=40,labels='planet',earth_ly=(0.00004,0.00004)),WP_PLANET))
    shots.append((Shot('mars','Mars','Sol',3390,S['mars'],Tc=13.3,r0=23000,Tapp=2.5,Torb=7,Tdep=6.2,Rend=55,earth_ly=(0.00004,2.4e-5)),WP_PLANET))
    # Jupiter cruise only (ends r11 phi-24); v43 frames appended in compose
    shots.append((Shot('jupiter_cruise','Jupiter','Sol',69911,S['jupiter'],Tc=12,r0=7880,Tapp=3.5,Torb=0.01,Tdep=0.01,Rend=11,earth_ly=(2.4e-5,8.2e-5),fwd_blend=False,sun_blend=0),WP_PLANET))
    shots[-1][0].T=12.0  # cruise only; approach/orbit/dep from v43
    shots.append((Shot('saturn','Saturn','Sol',58232,S['saturn'],Tc=10,r0=11250,Tapp=3,Torb=8,Tdep=4.7,Rend=55,earth_ly=(8.2e-5,1.5e-4)),WP_PLANET))
    shots.append((Shot('uranus','Uranus','Sol',25362,S['uranus'],Tc=10,r0=56800,Tapp=1.8,Torb=5,Tdep=3.7,Rend=50,earth_ly=(1.5e-4,3.0e-4)),WP_PLANET))
    shots.append((Shot('neptune','Neptune','Sol',24622,S['neptune'],Tc=8,r0=66200,Tapp=2,Torb=6,Tdep=4.9,Rend=50,earth_ly=(3.0e-4,4.8e-4)),WP_PLANET))
    shots.append((Shot('pluto','Pluto','Sol',1188,S.get('pluto',ARB),Tc=7,r0=1180000,Tapp=1.5,Torb=2.5,Tdep=1.0,Rend=60,earth_ly=(4.8e-4,6.2e-4)),WP_PLANET))
    # solar system lookback: Body Earth, depart anti-sun to 130AU, aim sunward
    shots.append((Shot('solar','Earth','Sol',6371,se,labels='solar',earth_ly=(6.2e-4,0.002),
        pullback=dict(T=29.7,r0=2*AU/6371,r1=130*AU/6371,dir=list(norm(-norm(se)+0.30*norm(np.cross(norm(se),[0,0,1])))),
                      aim=list(norm(se)),state='拉远回眸')),WP_PLANET))
    shots.append((Shot('proxima','Proxima','Milky Way',107280,ARB,Tc=18.2,r0=3.74e8,Tapp=3,Torb=3,Tdep=2.9,Rend=60,sun_blend=0,labels='star',earth_ly=(0.002,4.24)),[]))
    neb=[('orion','M 42',12*LY,13.3,112,6,2.7,1344),('horsehead','Horsehead Nebula',3.5*LY,2.0,60,5,2.3,1375),
         ('lagoon','M 8',55*LY,2.0,80,5,2.0,4100),('eagle','M 16',35*LY,2.0,80,5.5,2.3,5700),
         ('omega','NGC 5139',86*LY,2.5,100,5,2.0,15800),('galcenter','Milky Way Central Black Hole',50*LY,5.5,120,6,2.6,26000)]
    prev=4.24
    for key,body,R,Tc,r0,Torb,Tdep,dist in neb:
        shots.append((Shot(key,body,'Milky Way',R,ARB,Tc=Tc,r0=r0,Tapp=1.5,Torb=Torb,Tdep=Tdep,Rend=30,
            a=5.0,e=0.25,sun_blend=0,labels='nebula',earth_ly=(prev,dist)),[])); prev=dist
    # Milky Way lookback + three galaxies + laniakea/web/horizon pullbacks; dir from probe
    mwdir=S.get('mw_dir',[0.3,0.2,0.93]); m31dir=S.get('m31_dir',ARB)
    MWR=50000*LY
    shots.append((Shot('mw_lookback','Milky Way','Milky Way',MWR,ARB,labels='mw',earth_ly=(26000,80000),
        pullback=dict(T=17.3,r0=1.1,r1=2.6,dir=mwdir,state='拉远回眸')),
        [('太阳系','Sol','(0.6, 0.9, 1.0, 1.0)')]))
    shots.append((Shot('three_galaxies','Milky Way','Milky Way',MWR,ARB,labels='galaxy',earth_ly=(80000,400000),
        pullback=dict(T=16,r0=2.6,r1=7,dir=mwdir,state='拉远回眸')),[]))
    shots.append((Shot('andromeda','M 31','Milky Way',110000*LY,m31dir,Tc=26.2,r0=22.7,Tapp=3,Torb=14,Tdep=2.8,Rend=30,
        a=5.0,e=0.25,sun_blend=0,labels='galaxy',earth_ly=(400000,2.5e6)),[]))
    shots.append((Shot('local_group','M 31','Milky Way',110000*LY,m31dir,labels='galaxy',earth_ly=(2.5e6,4e6),
        pullback=dict(T=11.6,r0=1.5,r1=6,dir=m31dir,state='拉远回眸')),[]))
    shots.append((Shot('m87','M 87','Milky Way',60000*LY,ARB,Tc=4,r0=883,Tapp=1.5,Torb=3,Tdep=1.7,Rend=30,
        a=5.0,e=0.25,sun_blend=0,labels='galaxy',earth_ly=(4e6,53e6)),[]))
    shots.append((Shot('laniakea','Milky Way','Milky Way',MWR,ARB,labels='galaxy',earth_ly=(53e6,250e6),
        pullback=dict(T=13.5,r0=30,r1=180,dir=mwdir,state='拉远回眸')),[]))
    shots.append((Shot('cosmic_web','Milky Way','Milky Way',MWR,ARB,labels='galaxy',earth_ly=(250e6,2e9),
        pullback=dict(T=11.6,r0=180,r1=900,dir=mwdir,fwd_from=0.3,state='巡航')),[]))
    shots.append((Shot('horizon','Milky Way','Milky Way',MWR,ARB,labels='galaxy',earth_ly=(2e9,46.5e9),
        pullback=dict(T=20.5,r0=900,r1=6000,dir=mwdir,fwd_from=0.15,state='巡航')),[]))
    return shots
if False:
    shots=build(); manifest=[]; timeline=[]; tglob=0.0
    for i,(shot,wp) in enumerate(shots,1):
        fn=write_shot(i,shot,wp)
        dur=shot.T
        # numeric checks: phi monotonic for polar shots, speed min
        manifest.append(dict(idx=i,key=shot.key,body=shot.body,file=fn,duration=round(dur,2),
                             start=round(tglob,2),labels=shot.labels))
        for sec in range(int(math.floor(dur))+1):
            t=min(float(sec),dur); p=shot.pos(t); v=np.linalg.norm(shot.vel(t))
            e0,e1=shot.earth_ly; x=t/dur if dur else 0
            ed=math.exp(math.log(max(e0,1e-7))+(math.log(max(e1,1e-7))-math.log(max(e0,1e-7)))*x) if e0>0 else e1*x
            timeline.append(dict(t=round(tglob+t,1),segment=shot.key,target=shot.body,state=shot.state(t),
                speed_km_s=round(float(v),1),c_multiple=round(float(v/C),4),
                dist_target_km=float(f'{np.linalg.norm(p):.6g}'),dist_earth_ly=float(f'{ed:.6g}')))
        tglob+=dur
        if shot.key=='jupiter_cruise':
            # v43 block 25.5s appended; timeline from existing v43 json
            v43=json.load(open(f'{BASE}/speed_timeline_jupiter_back_v43.json'))
            for row in v43:
                timeline.append(dict(t=round(tglob+row['t'],1),segment='jupiter_v43',target='Jupiter',
                    state='接近' if row['t']<3.5 else ('掠过' if row['t']<15.5 else '回眸远离'),
                    speed_km_s=row['speed_km_s'],c_multiple=row['c_multiple'],
                    dist_target_km=float(f"{row['dist_Rj']*69911:.6g}"),dist_earth_ly=8.2e-5))
            manifest.append(dict(idx=i,key='jupiter_v43',body='Jupiter',file='REUSE_v43_frames',duration=25.5,start=round(tglob,2),labels='planet'))
            tglob+=25.5
    json.dump(manifest,open(f'{OUT}/manifest.json','w'),ensure_ascii=False,indent=1)
    json.dump(timeline,open(f'{BASE}/speed_timeline_full_v1.json','w'),ensure_ascii=False,indent=1)
    print('segments',len(manifest),'total_s',round(tglob,1))
    for m in manifest: print(m)

# ---- v2 fix shots (durations identical to v1) ----
FLARE_HI=['Set LensFlareBright 1.6','Set PseudoFlareBright 0.4','Set PointFlareBright 2.5','Set BloomBright 0.6','Set ExposureComp 0.2','Set StarMagnLimit 0']
DSO=['Set NebulaMagnLimit 0','Set ClusterMagnLimit 0','Set GalaxyMagnLimit -5']
def wp(name,parent,color='(1.0, 0.9, 0.6, 1.0)'): return [(name,parent,color)]
def build_fix(solar_dir=None):
    shots=[]; se=S['earth']; mwdir=S.get('mw_dir',[0.25,0.15,0.957]); m31dir=S.get('m31_dir',ARB)
    # seg09 solar lookback: pull back from Earth toward ecliptic-normal side, orbits on
    d1=list(norm(np.cross(norm(se),[0,0,1.0])))
    if solar_dir: d1=list(norm(solar_dir))
    shots.append((9,Shot('solar','Earth','Sol',AU,se,labels='solar',earth_ly=(6.2e-4,0.002),
        pullback=dict(T=29.7,r0=3,r1=105,dir=list(-norm(se)),dir1=d1,pow=1.15,
                      aim=list(norm(se)),aim1=list(-norm(d1)),state='拉远回眸'),
        extras=['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3','Set PointFlareBright 0.5','Set BloomBright 0.2']),WP_PLANET))
    # seg10 proxima: periapsis 30R, bright flare, no label soup
    shots.append((10,Shot('proxima','Proxima','Milky Way',107280,ARB,Tc=18.2,r0=3.74e8,Tapp=3,Torb=3,Tdep=2.9,
        Rend=200,a=72.7,e=0.45,rapp=110,sun_blend=0,labels='star_only',earth_ly=(0.002,4.24),extras=FLARE_HI),[]))
    neb=[('orion','M 42',12*LY,13.3,112,6,2.7,1344,'猎户座大星云',2.0),
         ('horsehead','Horsehead Nebula',3.5*LY,2.0,60,5,2.3,1375,'马头星云',3.0),
         ('lagoon','M 8',55*LY,2.0,80,5,2.0,4100,'礁湖星云',1.4),
         ('eagle','M 16',35*LY,2.0,80,5.5,2.3,5700,'鹰状星云',1.4),
         ('omega','NGC 5139',86*LY,2.5,100,5,2.0,15800,'欧米伽星团',1.4),
         ('galcenter','Milky Way Central Black Hole',50*LY,5.5,120,6,2.6,26000,'银河系中心',1.0)]
    prev=4.24
    for i,(key,body,R,Tc,r0,Torb,Tdep,dist,name,peri) in enumerate(neb,11):
        a=peri/0.75  # e=0.25 -> peri=a(1-e)
        shots.append((i,Shot(key,body,'Milky Way',R,ARB,Tc=Tc,r0=r0,Tapp=1.5,Torb=Torb,Tdep=Tdep,Rend=30,
            a=a,e=0.25,rapp=peri*2.6,sun_blend=0,labels='nebula_only',earth_ly=(prev,dist),extras=DSO),[])); prev=dist
    # seg19 andromeda fills screen
    shots.append((19,Shot('andromeda','M 31','Milky Way',110000*LY,m31dir,Tc=26.2,r0=22.7,Tapp=3,Torb=14,Tdep=2.8,Rend=3.2,
        a=1.27,e=0.25,rapp=1.9,sun_blend=0,labels='galaxy_only',earth_ly=(400000,2.5e6),extras=DSO),[]))
    shots.append((20,Shot('local_group','M 31','Milky Way',110000*LY,m31dir,labels='galaxy_only',earth_ly=(2.5e6,4e6),
        pullback=dict(T=11.6,r0=1.6,r1=5,dir=m31dir,state='拉远回眸'),extras=DSO),[]))
    shots.append((21,Shot('m87','M 87','Milky Way',60000*LY,ARB,Tc=4,r0=883,Tapp=1.5,Torb=3,Tdep=1.7,Rend=8,
        a=2.67,e=0.25,rapp=4.0,sun_blend=0,labels='galaxy_only',earth_ly=(4e6,53e6),extras=DSO),[]))
    MWR=50000*LY
    gal=['Set GalaxyMagnLimit 9','Set DSOBrightness 1.5','Set PointOverbright 1.5']
    shots.append((22,Shot('laniakea','Milky Way','Milky Way',MWR,ARB,labels='none',earth_ly=(53e6,250e6),
        pullback=dict(T=13.5,r0=300,r1=6000,dir=mwdir,state='拉远回眸'),extras=gal),[]))
    shots.append((23,Shot('cosmic_web','Milky Way','Milky Way',MWR,ARB,labels='none',earth_ly=(250e6,2e9),
        pullback=dict(T=11.6,r0=6000,r1=30000,dir=mwdir,fwd_from=0.3,state='巡航'),extras=gal),[]))
    shots.append((24,Shot('horizon','Milky Way','Milky Way',MWR,ARB,labels='none',earth_ly=(2e9,46.5e9),
        pullback=dict(T=20.5,r0=30000,r1=160000,dir=mwdir,fwd_from=0.15,state='巡航'),extras=gal),[]))
    return shots
if __name__=='__main__' and len(__import__('sys').argv)>1 and __import__('sys').argv[1]=='fix':
    import sys
    sd=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
    for idx,shot,w in build_fix(sd):
        fn=write_shot(idx,shot,w); print(idx,shot.key,fn,round(shot.T,2))
