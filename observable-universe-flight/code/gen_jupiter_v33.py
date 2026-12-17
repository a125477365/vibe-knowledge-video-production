import math, numpy as np, json
# v33 NEW GEOMETRY (user 2026-12-14 19:42):
# Approach from full-lit (sun) side to periapsis, elliptical half-orbit around to
# anti-sun (back) side -> camera naturally faces the Sun past Jupiter.
# Keep lookback angle while departing anti-sunward, Jupiter shrinks to a point,
# then turn forward (Goto Saturn). Sun bright near center, names post-overlay.
s=np.array([-0.4092421052210333,0.834986355363796,0.3678568820486321]); s=s/np.linalg.norm(s)  # spline-frame Jupiter->Sol az116.11 el21.58 (sign flip proven by v34 full-lit Jupiter)
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)   # orbit-plane lateral
w=np.cross(u,s)                                            # plane normal-ish
Rj=69911.0; PC=3.085677581e13
# Ellipse in s-u plane: phi measured from +s (sun side). r(phi): periapsis at phi=80deg
# Use polar ellipse with focus at Jupiter: r = a(1-e^2)/(1+e cos(phi-80deg))
a=6.05; e=0.289; PHI_P=80.0
def er(phi_deg): return a*(1-e*e)/(1+e*math.cos(math.radians(phi_deg-PHI_P)))
def ma(nu_deg):
    nu=math.radians(nu_deg); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    return E-e*math.sin(E)
# Orbit segment: phi 10deg -> 185deg over 12s (Kepler timing, periapsis fast)
PHI0,PHI1,T_ORB,T_APP,T_DEP=10.0,185.0,12.0,4.0,10.0
ma0,ma1=ma(PHI0-PHI_P),ma(PHI1-PHI_P)
def orb_pos(phi_deg):
    ph=math.radians(phi_deg)
    return er(phi_deg)*(math.cos(ph)*s+math.sin(ph)*u)
def orb_vel(phi_deg):
    nu=math.radians(phi_deg-PHI_P); dMdt=(ma1-ma0)/T_ORB
    dphi=dMdt/((1-e*e)**1.5/(1+e*math.cos(nu))**2)  # rad/s
    r=er(phi_deg); dr=a*(1-e*e)*e*math.sin(nu)/(1+e*math.cos(nu))**2*dphi
    ph=math.radians(phi_deg); c=math.cos(ph)*s+math.sin(ph)*u; dc=-math.sin(ph)*s+math.cos(ph)*u
    return dr*c+r*dphi*dc
def orb_acc(phi_deg):
    dt=0.01; nu=math.radians(phi_deg-PHI_P)
    dphi_deg=math.degrees((ma1-ma0)/T_ORB/((1-e*e)**1.5/(1+e*math.cos(nu))**2))
    return (orb_vel(phi_deg+dphi_deg*dt)-orb_vel(phi_deg-dphi_deg*dt))/(2*dt)
def quintic(p0,v0,a0,p1,v1,a1,T,t):
    c0,c1,c2=p0,v0,a0/2
    A=np.array([[T**3,T**4,T**5],[3*T**2,4*T**3,5*T**4],[6*T,12*T**2,20*T**3]])
    B=np.array([p1-(c0+c1*T+c2*T*T), v1-(c1+2*c2*T), a1-2*c2],dtype=float)
    c3,c4,c5=np.linalg.solve(A,B)
    return c0+c1*t+c2*t*t+c3*t**3+c4*t**4+c5*t**5
# Approach 0-4s: far sun-side (full-lit face, phase ~15deg) -> orbit start phi=10
dir0=math.cos(math.radians(15))*s+math.sin(math.radians(15))*u
app=(22*dir0,-4.0*dir0,np.zeros(3),orb_pos(PHI0),orb_vel(PHI0),orb_acc(PHI0),T_APP)
# Departure 16-26s: from phi=185 (anti-sun side) outward anti-sunward with lateral
# offset so Sun clears Jupiter limb; end ~95 Rj, Jupiter ~1.2% frame height (point).
p_end,v_end=orb_pos(PHI1),orb_vel(PHI1)
dep_end=-80*s+12.0*u+2.0*w
dep=(p_end,v_end,orb_acc(PHI1),dep_end,-10*s+0.5*u,np.zeros(3),T_DEP)
T_TOT=T_APP+T_ORB+T_DEP  # 26s spline, then Goto Saturn (turn forward)
def pos(t):
    if t<T_APP: return quintic(*app,t)
    if t<=T_APP+T_ORB:
        M=ma0+(ma1-ma0)*(t-T_APP)/T_ORB
        lo,hi=PHI0-PHI_P,PHI1-PHI_P
        for _ in range(60):
            mid=(lo+hi)/2
            if ma(mid)<M: lo=mid
            else: hi=mid
        return orb_pos((lo+hi)/2+PHI_P)
    return quintic(*dep,t-T_APP-T_ORB)
n=np.cross(s,u); n/=np.linalg.norm(n)
def quat(cdir,t=0):
    jd=-cdir/np.linalg.norm(cdir)  # toward Jupiter
    # Aim: Jupiter center until back side; then blend to midway Jupiter-Sun so
    # Sun sits near frame center beside Jupiter during lookback departure.
    k=0.0 if t<=14.0 else min(1.0,(t-14.0)/4.0); k=k*k*(3-2*k)
    aim=(1-k)*jd+k*(0.5*jd+0.5*s); f=aim/np.linalg.norm(aim); up=n.copy()
    r=np.cross(f,up); r/=np.linalg.norm(r); up2=np.cross(r,f)
    m=np.column_stack([r,up2,-f]); tr=np.trace(m)
    if tr>0:
        S=math.sqrt(tr+1)*2; q=np.array([0.25*S,(m[2,1]-m[1,2])/S,(m[0,2]-m[2,0])/S,(m[1,0]-m[0,1])/S])
    else:
        i=np.argmax(np.diag(m))
        if i==0:
            S=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=np.array([(m[2,1]-m[1,2])/S,0.25*S,(m[0,1]+m[1,0])/S,(m[0,2]+m[2,0])/S])
        elif i==1:
            S=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=np.array([(m[0,2]-m[2,0])/S,(m[0,1]+m[1,0])/S,0.25*S,(m[1,2]+m[2,1])/S])
        else:
            S=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=np.array([(m[1,0]-m[0,1])/S,(m[0,2]+m[2,0])/S,(m[1,2]+m[2,1])/S,0.25*S])
    return q/np.linalg.norm(q)
times=[round(0.2*i,3) for i in range(int(T_TOT/0.2)+1)]
knots=[(t,pos(t)) for t in times]
head=open('se_jupiter_half_v16.se').read().split('ClearSplinePaths')[0]
extra=('Set ShowLabelsMoons true\nSet ShowOrbitsMoons true\nSet LensFlareBright 1.2\nSet PseudoFlareBright 1.2\nSet PointFlareBright 1.5\nSet BloomBright 0.4\nSet ExposureComp 0.0\nClearWaypoints\nSet ShowLabelsWaypoints true\n'
'Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }\n'
'Waypoint "地球" { Parent "Earth" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 0.9, 1.0, 1.0) }\n')
L=[head+extra+'DeleteSplinePath "jupback28"\nDeleteSplinePath "sunpoint29"\nDeleteSplinePath "sunpoint30"\nDeleteSplinePath "sunpoint31"\nDeleteSplinePath "sunpoint32"\nClearSplinePaths','SplinePath "jupback36" {','Body "Jupiter"','Parent "Sol"','SyncRot false',f'Duration {T_TOT:.2f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
q0=quat(knots[0][1],0); L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
L.append('SplineData {'); pq=None
for t,p in knots:
    q=quat(p,t)
    if pq is not None and np.dot(q,pq)<0: q=-q
    pq=q; pp=p*Rj/PC
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "jupback36"','Goto { Time 0 }','PlaySplinePath "jupback36"',f'Wait {T_TOT:.2f}','Untrack','Select Saturn','Goto { Time 6 AccelTime 1.2 DriftTime 3 DecelTime 1.8 DistRad 6 Center true }','Wait 5.6']
open('se_jupiter_back_v36.se','w').write('\n'.join(L)+'\n')
tl=[]
for sec in range(int(T_TOT)+1):
    t=min(float(sec),T_TOT); dt=0.01
    vel=(pos(min(t+dt,T_TOT))-pos(max(t-dt,0)))/((min(t+dt,T_TOT)-max(t-dt,0)))*Rj
    p=pos(t); ph=math.degrees(math.acos(np.clip(p@s/np.linalg.norm(p),-1,1)))
    sunoff=math.degrees(math.acos(np.clip((-p/np.linalg.norm(p))@s,-1,1)))
    tl.append({"t":sec,"speed_km_s":round(float(np.linalg.norm(vel)),1),"speed_km_h":round(float(np.linalg.norm(vel)*3600)),"c_multiple":round(float(np.linalg.norm(vel)/299792.458),3),"dist_Rj":round(float(np.linalg.norm(p)),2),"phase_deg":round(ph,1),"bright_pct":round((1+math.cos(math.radians(ph)))/2*100,1),"sun_off_jupiter_dir_deg":round(sunoff,1),"jupiter_frame_h_pct":round(math.degrees(2*math.atan(1/np.linalg.norm(p)))/45*100,1)})
json.dump(tl,open('speed_timeline_jupiter_back_v36.json','w'),indent=1)
steps=[np.linalg.norm(knots[i+1][1]-knots[i][1])/(knots[i+1][0]-knots[i][0]) for i in range(len(knots)-1)]
print('knots',len(knots),'duration',T_TOT,'max knot step Rj/s',round(max(steps),2),'at t',times[int(np.argmax(steps))])
print('junction jumps 4s',np.linalg.norm(pos(3.999)-pos(4.001)),'16s',np.linalg.norm(pos(15.999)-pos(16.001)))
for row in tl: print(row)
