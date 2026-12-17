import math, numpy as np
s=np.array([-0.86,-0.35,0.35]); s=s/np.linalg.norm(s)  # sun dir from Jupiter (probe)
beta=math.radians(50)  # orbit plane tilt: phase 50..130 deg, mostly sunlit
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s); v=math.cos(beta)*s+math.sin(beta)*w
Rj=69911.0; a=6.05; e=0.289; PC=3.085677581e13
def er(nu): return a*(1-e*e)/(1+e*math.cos(math.radians(nu)))
def ma(nu):
    nu=math.radians(nu); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    if E<0: E+=2*math.pi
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
# approach from sun side: theta 40->90 (v=most sunward), 6s, offset flyby entry
for t,th,d in [(0.0,40,32),(2.2,58,16),(4.2,76,8.6),(6.0,90,er(0))]:
    c=math.cos(math.radians(th))*u+math.sin(math.radians(th))*v
    knots.append((t,d*Rj*c))
# ONE lap, 18s slow, Kepler timing
for k in range(1,25):
    nu=k*15; t=6.0+18.0*ma(nu%360)/(2*math.pi) if nu<360 else 24.0
    th=math.radians(90+nu); c=math.cos(th)*u+math.sin(th)*v
    knots.append((t,er(nu%360)*Rj*c))
# departure: exit anti-sun (-s), look back: Jupiter center, Sun/Earth behind near center
p0=knots[-1][1]
for dt,d,off in [(1.2,14,3.0),(2.4,26,2.0),(3.6,44,1.2),(5.0,80,0.6)]:
    p=-s*d*Rj+u*off*Rj
    knots.append((24.0+dt,p))
dur=knots[-1][0]
head=open('se_jupiter_ellipse_v12.se').read().split('ClearSplinePaths')[0]
L=[head+'ClearSplinePaths','SplinePath "jupone13" {','Body "Jupiter"','Parent "Sol"','SyncRot false',f'Duration {dur:.2f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"']
q0=quat(knots[0][1]); L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
L.append('SplineData {'); pq=None
for t,p in knots:
    q=quat(p)
    if pq is not None and np.dot(q,pq)<0: q=-q
    pq=q; pp=p/PC
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "jupone13"','Goto { Time 0 }','PlaySplinePath "jupone13"',f'Wait {dur:.2f}','Untrack','Select Saturn','Goto { Time 6 AccelTime 1.2 DriftTime 3 DecelTime 1.8 DistRad 6 Center true }','Wait 5.6']
open('se_jupiter_one_v13.se','w').write('\n'.join(L)+'\n')
print('dur',dur,'total',dur+5.6,'knots',len(knots))
