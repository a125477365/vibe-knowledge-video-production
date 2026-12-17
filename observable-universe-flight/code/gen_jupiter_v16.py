import math, numpy as np, json
s=np.array([0.86,0.35,-0.35])  # v15抽帧证明显相位反了:原向量实为反太阳方向,取反; s=s/np.linalg.norm(s)
beta=math.radians(50)
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s); v=math.cos(beta)*s+math.sin(beta)*w
Rj=69911.0; a=6.05; e=0.289; PC=3.085677581e13
def er(nu): return a*(1-e*e)/(1+e*math.cos(math.radians(nu)))
def ma(nu):
    nu=math.radians(nu); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    return E-e*math.sin(E)
n=np.cross(u,v); n/=np.linalg.norm(n)
def quat(cdir):
    f=-cdir/np.linalg.norm(cdir); up=n.copy()
    r=np.cross(f,up); r/=np.linalg.norm(r); up2=np.cross(r,f)
    m=np.column_stack([r,up2,-f]); t=np.trace(m)
    if t>0:
        S=math.sqrt(t+1)*2; q=np.array([0.25*S,(m[2,1]-m[1,2])/S,(m[0,2]-m[2,0])/S,(m[1,0]-m[0,1])/S])
    else:
        i=np.argmax(np.diag(m))
        if i==0:
            S=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=np.array([(m[2,1]-m[1,2])/S,0.25*S,(m[0,1]+m[1,0])/S,(m[0,2]+m[2,0])/S])
        elif i==1:
            S=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=np.array([(m[0,2]-m[2,0])/S,(m[0,1]+m[1,0])/S,0.25*S,(m[1,2]+m[2,1])/S])
        else:
            S=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=np.array([(m[1,0]-m[0,1])/S,(m[0,2]+m[2,0])/S,(m[1,2]+m[2,1])/S,0.25*S])
    return q/np.linalg.norm(q)
knots=[]
# approach sun-side offset: theta -55 -> 0, dist 26 -> er(-90)=5.54 Rj, 4.0s
for t,th,d in [(0.0,-55,26),(1.6,-38,15),(3.0,-18,8.5),(4.0,0,er(-90))]:
    c=math.cos(math.radians(th))*u+math.sin(math.radians(th))*v
    knots.append((t,d*Rj*c))
# HALF lap 10.0s by narration (17.1s total: approach4+half10+lookback3.1), Kepler
ma0,ma1=ma(-90),ma(90)
for k in range(1,13):
    th=k*15; nu=th-90
    t=4.0+10.0*(ma(nu)-ma0)/(ma1-ma0)
    c=math.cos(math.radians(th))*u+math.sin(math.radians(th))*v
    knots.append((t,er(nu)*Rj*c))
# departure anti-sun lookback, Jupiter/Sun/Earth near center line, 4s
for dt,d,off in [(0.6,11,2.2),(1.2,17,1.5),(1.8,26,1.0),(2.4,40,0.6),(3.1,65,0.3)]:
    knots.append((14.0+dt,-s*d*Rj+u*off*Rj))
dur=knots[-1][0]
head=open('se_jupiter_one_v13.se').read().split('ClearSplinePaths')[0]
head=head.replace('Set ShowLabelsNebulae false','Set ShowLabelsNebulae true').replace('Set ShowLabelsGalaxies false','Set ShowLabelsGalaxies true')
L=[head+'ClearSplinePaths','SplinePath "juphalf16" {','Body "Jupiter"','Parent "Sol"','SyncRot false',f'Duration {dur:.2f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
q0=quat(knots[0][1]); L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
L.append('SplineData {'); pq=None
for t,p in knots:
    q=quat(p)
    if pq is not None and np.dot(q,pq)<0: q=-q
    pq=q; pp=p/PC
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "juphalf16"','Goto { Time 0 }','PlaySplinePath "juphalf16"',f'Wait {dur:.2f}','Untrack','Select Saturn','Goto { Time 6 AccelTime 1.2 DriftTime 3 DecelTime 1.8 DistRad 6 Center true }','Wait 5.6']
open('se_jupiter_half_v16.se','w').write('\n'.join(L)+'\n')
# speed timeline per second from knot spline approx (finite diff on dense interp)
ts=np.array([k[0] for k in knots]); ps=np.array([k[1] for k in knots])
tl=[]
for sec in range(int(dur)+1):
    i=np.searchsorted(ts,sec); i=max(1,min(i,len(ts)-1))
    vel=np.linalg.norm(ps[i]-ps[i-1])/(ts[i]-ts[i-1])
    tl.append({"t":sec,"speed_km_s":round(float(vel),1),"speed_km_h":round(float(vel*3600)),"c_multiple":round(float(vel/299792.458),3),"dist_jupiter_km":round(float(np.linalg.norm(np.array([np.interp(sec,ts,ps[:,j]) for j in range(3)]))))})
json.dump(tl,open('speed_timeline_jupiter_half_v16.json','w'),indent=1)
print('dur',dur,'total',dur+5.6,'knots',len(knots)); print(tl)
