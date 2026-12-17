import math, numpy as np, json
# v42 fix v41 four defects (user 2026-12-14 23:00):
# 1 approach phi monotonic increasing (start phi=-28 -> periapsis 0 -> apoapsis 180),
#   same rotation direction whole shot, no reversal.
# 2 ONE spline for whole shot: no spline-end + Center/Track/Fly seams -> no pause.
# 3 departure quintic accelerating outward, no StopFly/Goto decel.
# 4 no Goto Saturn -> no second planet; end turns forward inside spline aim blend.
# Geometry: periapsis sun side, apoapsis anti-sun, sun enters frame at lookback.
s=np.array([-0.4133,0.8789,0.2382]); s=s/np.linalg.norm(s)  # fitted 1982-03-31 spline-frame Jupiter->Sol
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s)
Rj=69911.0; PC=3.085677581e13
a=6.05; e=0.289
def er(phi_deg): return a*(1-e*e)/(1+e*math.cos(math.radians(phi_deg)))
def ma(nu_deg):
    nu=math.radians(nu_deg); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    return E-e*math.sin(E)
PHI0,PHI1,T_ORB,T_APP,T_DEP=0.0,180.0,12.0,3.5,10.0
ma0,ma1=ma(PHI0),ma(PHI1)
def orb_pos(phi_deg):
    ph=math.radians(phi_deg)
    return er(phi_deg)*(math.cos(ph)*s+math.sin(ph)*u)
def orb_vel(phi_deg):
    nu=math.radians(phi_deg); dMdt=(ma1-ma0)/T_ORB
    dphi=dMdt/((1-e*e)**1.5/(1+e*math.cos(nu))**2)
    r=er(phi_deg); dr=a*(1-e*e)*e*math.sin(nu)/(1+e*math.cos(nu))**2*dphi
    ph=nu; c=math.cos(ph)*s+math.sin(ph)*u; dc=-math.sin(ph)*s+math.cos(ph)*u
    return dr*c+r*dphi*dc
def orb_acc(phi_deg):
    dt=0.01; nu=math.radians(phi_deg)
    dphi_deg=math.degrees((ma1-ma0)/T_ORB/((1-e*e)**1.5/(1+e*math.cos(nu))**2))
    return (orb_vel(phi_deg+dphi_deg*dt)-orb_vel(phi_deg-dphi_deg*dt))/(2*dt)
def quintic(p0,v0,a0,p1,v1,a1,T,t):
    c0,c1,c2=p0,v0,a0/2
    A=np.array([[T**3,T**4,T**5],[3*T**2,4*T**3,5*T**4],[6*T,12*T**2,20*T**3]])
    B=np.array([p1-(c0+c1*T+c2*T*T), v1-(c1+2*c2*T), a1-2*c2],dtype=float)
    c3,c4,c5=np.linalg.solve(A,B)
    return c0+c1*t+c2*t*t+c3*t**3+c4*t**4+c5*t**5
# Approach: phi=-28deg, r=13 -> periapsis phi=0. Start velocity tangential
# (same +phi sense) + inward, so rotation direction never reverses.
def app_pos(t):
    x=t/T_APP
    r=11.0+(er(0)-11.0)*(-1.5*x**3+2*x**2+0.5*x)
    phi=-24.0+24.0*(1.4*x**3-0.7*x**2+0.3*x)
    ph=math.radians(phi)
    return r*(math.cos(ph)*s+math.sin(ph)*u)
# Departure: apoapsis -> far anti-sun with lateral -u offset (continuing same
# rotation sense), end velocity larger: accelerating away, distance monotonic.
def dep_pos(t):
    x=t/T_DEP
    r=7.8*math.exp(math.log(77.0/7.8)*x**2)
    phi=180.0+38.0*(1-math.exp(-2.2*x))/(1-math.exp(-2.2))
    ph=math.radians(phi)
    return r*(math.cos(ph)*s+math.sin(ph)*u)+3.0*x*x*w
T_TOT=T_APP+T_ORB+T_DEP
def pos(t):
    if t<T_APP: return app_pos(t)
    if t<=T_APP+T_ORB:
        M=ma0+(ma1-ma0)*(t-T_APP)/T_ORB
        lo,hi=PHI0,PHI1
        for _ in range(60):
            mid=(lo+hi)/2
            if ma(mid)<M: lo=mid
            else: hi=mid
        return orb_pos((lo+hi)/2)
    return dep_pos(t-T_APP-T_ORB)
def vel(t):
    dt=0.005; t0,t1=max(t-dt,0),min(t+dt,T_TOT)
    return (pos(t1)-pos(t0))/(t1-t0)
n=np.cross(s,u); n/=np.linalg.norm(n)
def smooth(x): x=min(max(x,0.0),1.0); return x*x*(3-2*x)
def quat(p,t):
    jd=-p/np.linalg.norm(p)                    # toward Jupiter
    # after apoapsis blend aim to Jupiter-Sun midpoint so Sun enters near centre
    f_blend=smooth((t-(T_APP+T_ORB-2.0))/4.0)
    aim=jd*(1-0.5*f_blend)+s*(0.5*f_blend); aim/=np.linalg.norm(aim)
    # final 2.5s: turn forward along velocity (planet shrunk to point by then)
    f_fwd=smooth((t-(T_TOT-2.5))/2.5)
    if f_fwd>0:
        v=vel(t); v/=np.linalg.norm(v)
        aim=aim*(1-f_fwd)+v*f_fwd; aim/=np.linalg.norm(aim)
    f=aim; up=n.copy()
    r=np.cross(f,up); r/=np.linalg.norm(r); up2=np.cross(r,f)
    # v41 measured Jupiter ~x62% when aiming at it: compensate +9deg yaw right
    yaw=math.radians(3.0); f=math.cos(yaw)*f+math.sin(yaw)*r; f/=np.linalg.norm(f)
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
# numeric checks
ts=np.arange(0,T_TOT+1e-9,0.05)
phis=[]; speeds=[]; dists=[]
for t in ts:
    p=pos(t); phis.append(math.degrees(math.atan2(p@u,p@s)))
    speeds.append(np.linalg.norm(vel(t))); dists.append(np.linalg.norm(p))
phis=np.unwrap(np.radians(phis)); phis=np.degrees(phis)
dep_i=int((T_APP+T_ORB)/0.05)
print('phi start/min/max/end',round(phis[0],1),round(phis.min(),1),round(phis.max(),1),round(phis[-1],1),
      'phi monotonic increasing:',bool(np.all(np.diff(phis)>-0.05)),'min dphi',round(float(np.diff(phis).min()),3),'at',round(float(ts[int(np.argmin(np.diff(phis)))]),2))
print('speed Rj/s min',round(min(speeds),3),'at t',round(ts[int(np.argmin(speeds))],2),
      'apoapsis speed',round(speeds[dep_i],3),'end speed',round(speeds[-1],3))
print('departure dist monotonic:',bool(np.all(np.diff(dists[dep_i:])>0)),
      'departure speed monotonic after +2s:',bool(np.all(np.diff(speeds[dep_i+40:])>-0.01)))
print('dist start/peri/apo/end',round(dists[0],2),round(dists[int(T_APP/0.05)],2),round(dists[dep_i],2),round(dists[-1],2))
times=[round(0.2*i,3) for i in range(int(T_TOT/0.2)+1)]
knots=[(t,pos(t)) for t in times]
head=open('se_jupiter_back_v41c.se').read().split('SplinePath')[0]
L=[head.rstrip(),'','SplinePath "jupback43" {','Body "Jupiter"','Parent "Sol"','SyncRot false',f'Duration {T_TOT:.2f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
q0=quat(knots[0][1],0); L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
L.append('SplineData {'); pq=None
for t,p in knots:
    q=quat(p,t)
    if pq is not None and np.dot(q,pq)<0: q=-q
    pq=q; pp=p*Rj/PC
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "jupback43"','Goto { Time 0 }','PlaySplinePath "jupback43"',f'Wait {T_TOT:.2f}']
open('se_jupiter_back_v43.se','w').write('\n'.join(L)+'\n')
tl=[]
for sec in range(int(T_TOT)+1):
    t=min(float(sec),T_TOT); p=pos(t); v=vel(t)*Rj
    ph=math.degrees(math.acos(np.clip(p@s/np.linalg.norm(p),-1,1)))
    tl.append({"t":sec,"speed_km_s":round(float(np.linalg.norm(v)),1),"c_multiple":round(float(np.linalg.norm(v)/299792.458),3),
               "dist_Rj":round(float(np.linalg.norm(p)),2),"phase_deg":round(ph,1),
               "jupiter_frame_h_pct":round(math.degrees(2*math.atan(1/np.linalg.norm(p)))/45*100,1)})
json.dump(tl,open('speed_timeline_jupiter_back_v43.json','w'),indent=1)
print('duration',T_TOT,'knots',len(knots))
for row in tl: print(row)
