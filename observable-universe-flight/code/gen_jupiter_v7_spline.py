import math
import numpy as np
s=np.array([-0.695,-0.394,-0.602]); s=s/np.linalg.norm(s)
# orbit basis: v = most sunward dir in plane, u perp
beta=math.radians(55)
# choose u perpendicular to s, roughly horizontal: u = normalize(cross(s, z?)) pick ref (0,0,1)
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s)  # perp to s, in plane containing s
v=math.cos(beta)*s+math.sin(beta)*w
print('s',s,'u',u,'w',w,'v',v,'v.s',v@s)
Rj=69911.0; a=6.05; e=0.289; PC=3.085677581e13
def ellipse_r(nu):
    return a*(1-e*e)/(1+e*math.cos(math.radians(nu)))
def mean_anom(nu):
    nu=math.radians(nu); E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    if E<0: E+=2*math.pi
    return E-e*math.sin(E)
n=np.cross(u,v); n/=np.linalg.norm(n)
def quat_for(cdir):
    f=-cdir; up=n.copy()
    r=np.cross(f,up); r/=np.linalg.norm(r); up2=np.cross(r,f)
    # rotation matrix columns r, up2, -f
    m=np.column_stack([r,up2,-f])
    t=np.trace(m)
    if t>0:
        S=math.sqrt(t+1)*2; qw=0.25*S; qx=(m[2,1]-m[1,2])/S; qy=(m[0,2]-m[2,0])/S; qz=(m[1,0]-m[0,1])/S
    else:
        i=np.argmax(np.diag(m))
        if i==0:
            S=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; qw=(m[2,1]-m[1,2])/S; qx=0.25*S; qy=(m[0,1]+m[1,0])/S; qz=(m[0,2]+m[2,0])/S
        elif i==1:
            S=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; qw=(m[0,2]-m[2,0])/S; qx=(m[0,1]+m[1,0])/S; qy=0.25*S; qz=(m[1,2]+m[2,1])/S
        else:
            S=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; qw=(m[1,0]-m[0,1])/S; qx=(m[0,2]+m[2,0])/S; qy=(m[1,2]+m[2,1])/S; qz=0.25*S
    q=np.array([qw,qx,qy,qz]); return q/np.linalg.norm(q)
knots=[]  # t, pos_km, cdir
# approach theta 20->90
app=[(0.0,20,34),(2.6,45,17),(4.8,70,8.5),(6.6,90,ellipse_r(0))]
for t,th,d in app:
    c=math.cos(math.radians(th))*u+math.sin(math.radians(th))*v
    knots.append((t,d*Rj*c,c))
# orbit nu 15..720, Trev9
prevM=0; t0=6.6
for k in range(1,49):
    nu=k*15; M=mean_anom(nu%360)+2*math.pi*(nu//360)
    t=t0+9.0*M/(2*math.pi)
    th=math.radians(90+nu); c=math.cos(th)*u+math.sin(th)*v
    knots.append((t,ellipse_r(nu%360)*Rj*c,c))
tend=knots[-1][0]
# departure spiral: theta continue 90+720=810 -> +35deg, r log to 96Rj over 6.5s
for i,(dt,dth,d) in enumerate([(1.3,14,10),(2.6,24,18),(3.9,31,32),(5.2,36,56),(6.5,40,96)]):
    th=math.radians(810+dth); c=math.cos(th)*u+math.sin(th)*v
    knots.append((tend+dt,d*Rj*c,c))
dur=knots[-1][0]
head=open('se_jupiter_ellipse_v3.se').read().split('Waypoint')[0]
lines=[head]
lines.append('SplinePath "juppath" {')
lines.append('Body "Jupiter"')
lines.append('Parent "Sol"')
lines.append('SyncRot false')
lines.append(f'Duration {dur:.2f}')
lines.append('PosSpline "Catmull-Rom"')
lines.append('RotSpline "Catmull-Rom"\nStereoSpline "Catmull-Rom"')
q0=quat_for(knots[0][2])
lines.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
lines.append('SplineData {')
prevq=None
for t,p,c in knots:
    q=quat_for(c)
    if prevq is not None and np.dot(q,prevq)<0: q=-q
    prevq=q
    pp=p/PC
    lines.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
lines.append('}')
lines.append('}')
lines.append('Select "juppath"')
lines.append('Goto { Time 0 }')
lines.append('PlaySplinePath "juppath"')
lines.append(f'Wait {dur:.2f}')
lines.append('Untrack')
lines.append('Select Saturn')
lines.append('Goto { Time 11 AccelTime 2.5 DriftTime 6 DecelTime 2.5 DistRad 6 Center true }')
lines.append('Wait 9.2')
open('se_jupiter_ellipse_v7.se','w').write('\n'.join(lines)+'\n')
print('dur spline',dur,'total',dur+10.6,'knots',len(knots))
