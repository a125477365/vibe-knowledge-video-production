import math, numpy as np, json
# v18: sun clear of limb, aim midway Jupiter-Sun, waypoint labels Sun/Earth, flare up. v17: smooth dense knots. Sun dir = v16 flipped sign (v15 frames: mid-half crescent+sun glare => v15 s was anti-sun).
s=np.array([0.410,0.847,0.339]); s=s/np.linalg.norm(s)  # calibrated sunscan19: az64 el20, sun centroid theta240/270 consistent
beta=math.radians(50)
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s); v=math.cos(beta)*s+math.sin(beta)*w
Rj=69911.0; a=6.05; e=0.289; PC=3.085677581e13
def er(nu_deg): return a*(1-e*e)/(1+e*math.cos(math.radians(nu_deg)))
def ma(nu_deg):
    nu=math.radians(nu_deg); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    return E-e*math.sin(E)
ma0,ma1=ma(-90),ma(90)
def half_pos(theta_deg):
    th=math.radians(theta_deg); c=math.cos(th)*u+math.sin(th)*v
    return er(theta_deg-90)*c
def half_vel(theta_deg):
    nu=math.radians(theta_deg-90); dMdt=(ma1-ma0)/10.0
    dth=dMdt/((1-e*e)**1.5/(1+e*math.cos(nu))**2)
    r=er(theta_deg-90); dr=a*(1-e*e)*e*math.sin(nu)/(1+e*math.cos(nu))**2*dth
    th=math.radians(theta_deg); c=math.cos(th)*u+math.sin(th)*v; dc=-math.sin(th)*u+math.cos(th)*v
    return dr*c+r*dth*dc
def half_acc(theta_deg):
    dt=0.01; dth=math.degrees((ma1-ma0)/10.0/((1-e*e)**1.5/(1+e*math.cos(math.radians(theta_deg-90)))**2))
    return (half_vel(theta_deg+dth*dt)-half_vel(theta_deg-dth*dt))/(2*dt)
def quintic(p0,v0,a0,p1,v1,a1,T,t):
    # scalar or vector quintic Hermite
    c0,c1,c2=p0,v0,a0/2
    A=np.array([[T**3,T**4,T**5],[3*T**2,4*T**3,5*T**4],[6*T,12*T**2,20*T**3]])
    B=np.array([p1-(c0+c1*T+c2*T*T), v1-(c1+2*c2*T), a1-2*c2],dtype=float)
    c3,c4,c5=np.linalg.solve(A,B)
    return c0+c1*t+c2*t*t+c3*t**3+c4*t**4+c5*t**5
# approach 0-4s: sun-side 18Rj (phase45, bright85%) -> half start, C2 matched
dir0=0.6*s+0.6*u; dir0/=np.linalg.norm(dir0)
app=(18*dir0,-3.5*dir0,np.zeros(3),half_pos(0),half_vel(0),half_acc(0),4.0)
# departure 14-17.1s: phi/r/h quintics -> -44Rj*s-1.5Rj*u (sun 2deg off view center, beside limb)
p_end,v_end=half_pos(180),half_vel(180)
phi1=math.atan2(46,4.6); r1=math.hypot(46,4.6)
dep_phi=(0.0,(v_end@(-s))/5.54,0.0,phi1,0.0,0.0,3.1)
dep_r=(5.54,v_end@(-u),0.0,r1,26.0,0.0,3.1)
dep_h=(0.0,v_end@w,0.0,0.0,0.0,0.0,3.1)
def pos(t):
    if t<4.0: return quintic(*app,t)
    if t<=14.0:
        M=ma0+(ma1-ma0)*(t-4.0)/10.0
        lo,hi=-90.0,90.0
        for _ in range(60):
            mid=(lo+hi)/2
            if ma(mid)<M: lo=mid
            else: hi=mid
        return half_pos((lo+hi)/2+90)
    tt=t-14.0
    phi=quintic(*dep_phi,tt); r=quintic(*dep_r,tt); h=quintic(*dep_h,tt)
    return r*(math.cos(phi)*(-u)+math.sin(phi)*(-s))+h*w
n=np.cross(u,v); n/=np.linalg.norm(n)
def quat(cdir,t=0):
    jd=-cdir/np.linalg.norm(cdir)
    # lookback: blend aim from Jupiter center to midway Jupiter-Sun direction (14->15.2s)
    k=0.0 if t<=14.0 else min(1.0,(t-14.0)/1.2); k=k*k*(3-2*k)
    aim=jd*(1-0.5*k)+s*(0.5*k); f=aim/np.linalg.norm(aim); up=n.copy()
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
times=[round(0.2*i,3) for i in range(86)]+[17.1]  # 0..17.0 step0.2, +17.1
knots=[(t,pos(t)) for t in times]
head=open('se_jupiter_half_v16.se').read().split('ClearSplinePaths')[0]
head=head.replace('Set LabelsSize 1.3','Set LabelsSize 1.5')
extra='''Set ShowLabelsWaypoints true
Set LensFlareBright 2.5
Set PseudoFlareBright 2.0
Set PointFlareBright 3.0
Set BloomBright 0.9
Set ExposureComp 0.5
ClearWaypoints
Waypoint "太阳" { Parent "Sol" Label true Visible true Shape "Circle" RadiusKm 700000 Color (1.0, 0.85, 0.3, 0.9) LabelColor (1.0, 0.9, 0.4, 1.0) }
Waypoint "地球" { Parent "Sol|Earth" Label true Visible true Shape "Circle" RadiusKm 20000 Color (0.4, 0.8, 1.0, 0.9) LabelColor (0.6, 0.9, 1.0, 1.0) }
'''
L=[head+extra+'ClearSplinePaths','SplinePath "juphalf19" {','Body "Jupiter"','Parent "Sol"','SyncRot false','Duration 17.10','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
q0=quat(knots[0][1],0); L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
L.append('SplineData {'); pq=None
for t,p in knots:
    q=quat(p,t)
    if pq is not None and np.dot(q,pq)<0: q=-q
    pq=q; pp=p*Rj/PC
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "juphalf19"','Goto { Time 0 }','PlaySplinePath "juphalf19"','Wait 17.10','Untrack','Select Saturn','Goto { Time 6 AccelTime 1.2 DriftTime 3 DecelTime 1.8 DistRad 6 Center true }','Wait 5.6']
open('se_jupiter_half_v19.se','w').write('\n'.join(L)+'\n')
# QC numeric + speed timeline
tl=[]
for sec in range(18):
    t=min(float(sec),17.1); dt=0.01
    vel=(pos(min(t+dt,17.1))-pos(max(t-dt,0)))/((min(t+dt,17.1)-max(t-dt,0)))*Rj
    p=pos(t); ph=math.degrees(math.acos(np.clip(p@s/np.linalg.norm(p),-1,1)))
    sunoff=math.degrees(math.acos(np.clip((-p/np.linalg.norm(p))@s,-1,1)))
    tl.append({"t":sec,"speed_km_s":round(float(np.linalg.norm(vel)),1),"speed_km_h":round(float(np.linalg.norm(vel)*3600)),"c_multiple":round(float(np.linalg.norm(vel)/299792.458),3),"dist_jupiter_km":round(float(np.linalg.norm(p)*Rj)),"dist_Rj":round(float(np.linalg.norm(p)),2),"phase_deg":round(ph,1),"bright_pct":round((1+math.cos(math.radians(ph)))/2*100,1),"sun_off_view_deg":round(sunoff,1)})
json.dump(tl,open('speed_timeline_jupiter_half_v19.json','w'),indent=1)
steps=[np.linalg.norm(knots[i+1][1]-knots[i][1])/(knots[i+1][0]-knots[i][0]) for i in range(len(knots)-1)]
print('knots',len(knots),'max knot step speed Rj/s',round(max(steps),2),'at t',times[int(np.argmax(steps))])
print('junction pos jump 4s',np.linalg.norm(pos(3.999)-pos(4.001)),'14s',np.linalg.norm(pos(13.999)-pos(14.001)))
for row in tl: print(row)
